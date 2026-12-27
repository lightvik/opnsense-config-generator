#!/usr/bin/env python3
"""Rebuild opnsense_reference/ from the OPNsense core and plugins sources.

Sources are the GitHub tarballs of the pinned tag or, with --core/--plugins, local checkouts of
that same tag. A few files of the base system come from the matching release branch of opnsense/src
and from opnsense/ports. The directory is replaced only when everything was read successfully, so a
network error can never leave a mix of two versions behind.
"""

import argparse
import ast
import csv
import io
import json
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path

from lxml import etree

ROOT = Path(__file__).resolve().parent.parent
REFERENCE_DIR = ROOT / "opnsense_reference"
VERSION_PY = ROOT / "opnsense_config_generator" / "version.py"

MODELS = "/mvc/app/models/OPNsense/"
# Plugins whose models are shipped. ACL privileges and HA sync items are taken from every plugin.
PLUGINS = (
    "databases/redis",
    "dns/bind",
    "dns/ddclient",
    "dns/dnscrypt-proxy",
    "emulators/qemu-guest-agent",
    "mail/postfix",
    "mail/rspamd",
    "net-mgmt/lldpd",
    "net-mgmt/net-snmp",
    "net-mgmt/netdata",
    "net-mgmt/telegraf",
    "net-mgmt/zabbix-agent",
    "net-mgmt/zabbix-proxy",
    "net/chrony",
    "net/cloudflared",
    "net/freeradius",
    "net/frr",
    "net/haproxy",
    "net/mdns-repeater",
    "net/ntopng",
    "net/relayd",
    "net/tayga",
    "net/zerotier",
    "security/acme-client",
    "security/clamav",
    "security/crowdsec",
    "security/maltrail",
    "security/netbird",
    "security/openconnect",
    "security/stunnel",
    "security/tailscale",
    "security/tinc",
    "security/tor",
    "security/wazuh-agent",
    "sysutils/apcupsd",
    "sysutils/git-backup",
    "sysutils/nextcloud-backup",
    "sysutils/node_exporter",
    "sysutils/nut",
    "sysutils/sftp-backup",
    "www/c-icap",
    "www/caddy",
    "www/nginx",
    "www/squid",
)
FIELD_TYPES = "src/opnsense/mvc/app/models/OPNsense/{}/FieldTypes/{}.php"
DEFAULT_CONFIG = "src/etc/config.xml.sample"
PORT_FIELD = FIELD_TYPES.format("Base", "PortField")
PROPOSAL_FIELD = FIELD_TYPES.format("IPsec", "IPsecProposalField")
KEA_OPTION_FIELD = FIELD_TYPES.format("Kea", "KeaOptionDataField")
COUNTRIES = "contrib/iana/tzdata-iso3166.tab"
TIMEZONES = "contrib/iana/tzdata-zone.tab"
DHCP_OPTIONS = "contrib/iana/dhcpv4-options.csv"
DHCP6_OPTIONS = "contrib/iana/dhcpv6-parameters-2.csv"
SYSTEM_INC = "src/etc/inc/system.inc"
MONIT = "src/opnsense/mvc/app/models/OPNsense/Monit/Monit.php"
DYNDNS_ACCOUNTS = "dns/ddclient/src/opnsense/scripts/ddclient/lib/account/"
CORE_FILES = (
    DEFAULT_CONFIG,
    PORT_FIELD,
    PROPOSAL_FIELD,
    KEA_OPTION_FIELD,
    COUNTRIES,
    TIMEZONES,
    DHCP_OPTIONS,
    DHCP6_OPTIONS,
    SYSTEM_INC,
    MONIT,
)
RAW = "https://raw.githubusercontent.com/opnsense"
SYSTEM_FILES = {
    "protocols": RAW + "/src/stable/{release}/lib/libc/net/protocols",
    "master.passwd": RAW + "/src/stable/{release}/etc/master.passwd",
    "group": RAW + "/src/stable/{release}/etc/group",
    "regdomain.xml": RAW + "/src/stable/{release}/lib/lib80211/regdomain.xml",
    "UIDs": RAW + "/ports/{tag}/UIDs",
    "GIDs": RAW + "/ports/{tag}/GIDs",
}
# OPNsense/Base/FieldTypes/ProtocolField.php hides the IPv6 extension headers
IPV6_EXTENSIONS = {"ipv6-route", "ipv6-frag", "ipv6-opts", "ipv6-nonxt", "mobility-header"}

Files = dict[str, bytes]


class SyncError(Exception):
    pass


def pinned_version() -> str:
    match = re.search(r'^OPNSENSE_VERSION = "([^"]+)"', VERSION_PY.read_text(), re.MULTILINE)
    if match is None:
        raise SyncError(f"OPNSENSE_VERSION not found in {VERSION_PY}")
    return match.group(1)


def wanted(path: str) -> bool:
    if path in CORE_FILES:
        return True
    if path.endswith(".xml"):
        return MODELS in path and "/Menu/" not in path
    if path.endswith(".py"):
        return path.startswith(DYNDNS_ACCOUNTS)
    return path.endswith(".inc") and "/plugins.inc.d/" in path


def download(url: str) -> bytes:
    print(f"Downloading {url}")
    request = urllib.request.Request(url, headers={"User-Agent": "opnsense-config-generator/sync"})
    with urllib.request.urlopen(request, timeout=120) as response:
        data: bytes = response.read()
    return data


def read_tarball(repo: str, tag: str) -> Files:
    url = f"https://codeload.github.com/{repo}/tar.gz/refs/tags/{tag}"
    archive = io.BytesIO(download(url))
    files: Files = {}
    with tarfile.open(fileobj=archive, mode="r:gz") as tar:
        for member in tar:
            path = member.name.partition("/")[2]
            if member.isfile() and wanted(path):
                stream = tar.extractfile(member)
                assert stream is not None
                files[path] = stream.read()
    return files


def read_checkout(checkout: Path, tag: str) -> Files:
    result = subprocess.run(
        ["git", "-C", str(checkout), "describe", "--tags", "--exact-match"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.stdout.strip() != tag:
        raise SyncError(f"{checkout} is not a checkout of tag {tag}: {result.stdout.strip()!r}")
    paths = (p for p in checkout.rglob("*") if p.is_file())
    return {
        relative: path.read_bytes()
        for path in paths
        if wanted(relative := path.relative_to(checkout).as_posix())
    }


def collect_models(core: Files, plugins: Files) -> Files:
    """Map '<Module>/<Model>.xml' to the model file, for core and for the shipped plugins."""
    for plugin in PLUGINS:
        if not any(path.startswith(f"{plugin}/src") and MODELS in path for path in plugins):
            raise SyncError(f"no models found for plugin {plugin}")
    shipped = tuple(f"{plugin}/src/" for plugin in PLUGINS)
    sources = core | {p: data for p, data in plugins.items() if p.startswith(shipped)}
    models: Files = {}
    for path, data in sorted(sources.items()):
        if not path.endswith(".xml") or MODELS not in path or "/ACL/" in path:
            continue
        if etree.fromstring(data).tag != "model":
            continue
        name = path.partition(MODELS)[2]
        if name in models:
            raise SyncError(f"model {name} is defined twice")
        models[name] = data
    return models


def privileges(files: Files) -> list[str]:
    names = {
        str(node.tag)
        for path, data in files.items()
        if path.endswith("/ACL/ACL.xml")
        for node in etree.fromstring(data)
        if isinstance(node.tag, str)
    }
    return sorted(names)


def ha_sync_items(files: Files) -> list[str]:
    """Item ids offered by 'configctl system ha options': the *_xmlrpc_sync() plugin hooks."""
    ids: set[str] = set()
    for path, data in files.items():
        if path.endswith(".inc"):
            source = data.decode()
            for body in re.findall(r"function \w+_xmlrpc_sync\(\)\n\{(.*?)\n\}", source, re.DOTALL):
                ids.update(re.findall(r"""'id'\]?\s*=>?\s*'([^']+)'""", body))
    return sorted(ids)


def port_names(source: str) -> dict[str, int]:
    body = source.partition("$wellknownservices = [")[2].partition("];")[0]
    return {name: int(port) for name, port in re.findall(r"'([^']+)' => (\d+)", body)}


def ipsec_proposals(source: str) -> dict[str, list[str]]:
    def options(function: str) -> list[str]:
        body = source.partition(f"function {function}()")[2].partition("\n    }")[0]
        return re.findall(r"^\s*'([^']+)' =>", body, re.MULTILINE)

    common = options("commonOptions")
    return {
        "1": common + options("AeadPhase1"),
        "2": common + options("AeadPhase2"),
    }


def kea_encodings(source: str, family: str) -> dict[str, list[str]]:
    """DHCP option number -> encodings besides 'hex'."""
    names = dict(re.findall(r"case (\w+) = '([^']+)';", source))
    body = source.partition(f"const {family}_OPTION_TYPES = [")[2].partition("];")[0]
    # a comment in between can contain brackets, so go line by line
    lines = re.findall(r"^\s*(\d+)\s*=> \[([^\]]*)\]", body, re.MULTILINE)
    return {
        code: [names[name] for name in re.findall(r"KeaEncoding::(\w+)->value", encodings)]
        for code, encodings in lines
    }


def php_lists(source: str, variable: str) -> dict[str, list[str]]:
    """private $variable = ['key' => ['item', ...], ...];"""
    body = source.partition(f"private ${variable} = [")[2].partition("];")[0]
    pairs = re.findall(r"'(\w+)'\s*=>\s*\[([^\]]*)\]", body)
    return {key: re.findall(r"'([^']+)'", items) for key, items in pairs}


def tab_column(data: bytes, column: int) -> list[str]:
    lines = (line for line in data.decode().splitlines() if line and not line.startswith("#"))
    return sorted({line.split("\t")[column] for line in lines})


def locales(source: str) -> list[str]:
    body = source.partition("function get_locale_list()")[2].partition("\n}")[0]
    return re.findall(r"\$locales\['([^']+)'\] =", body)


def protocols(source: str) -> list[str]:
    names = []
    for line in source.splitlines():
        parts = line.split()
        if len(parts) >= 4 and not line.startswith("#") and int(parts[1]) > 0:
            names.append(parts[0].lower())
    return sorted(set(names) - IPV6_EXTENSIONS)


def accounts(*tables: bytes) -> list[str]:
    """Names in the first column of passwd and group files."""
    lines = (line for table in tables for line in table.decode().splitlines())
    names = {line.partition(":")[0] for line in lines if line and not line.startswith("#")}
    return sorted(names - {"root"})


def timezones(tab: bytes) -> list[str]:
    """get_zoneinfo() in system.inc adds /usr/share/zoneinfo/Etc to the zones of zone.tab."""
    names = ["GMT", "GMT0", "Greenwich", "UCT", "UTC", "Universal", "Zulu"]
    names += [f"GMT-{hours}" for hours in range(15)] + [f"GMT+{hours}" for hours in range(13)]
    return sorted([*tab_column(tab, 2), *(f"Etc/{name}" for name in names)])


def wireless_countries(table: bytes) -> dict[str, str]:
    """Country code -> regulatory domain, as in scripts/interfaces/list_regdomain.py of OPNsense."""
    result = {}
    for country in etree.fromstring(table).iterfind("country-codes/country"):
        domain = country.find("rd")
        assert domain is not None
        result[str(country.get("id"))] = str(domain.get("ref"))
    return dict(sorted(result.items()))


def wireless_domains(table: bytes) -> list[str]:
    domains = etree.fromstring(table).iterfind("regulatory-domains/rd")
    return sorted(str(domain.get("id")) for domain in domains)


def dhcp_options(table: bytes, with_unassigned: bool) -> list[str]:
    """Same selection as scripts/{dnsmasq,kea}/*_dhcp_options.py in OPNsense."""
    skipped = {"pad", "end"}
    if not with_unassigned:
        skipped |= {"unassigned", "removed/unassigned"}
    codes: set[int] = set()
    for row in csv.reader(io.StringIO(table.decode())):
        numbers = [int(part) for part in row[0].split("-") if part.isdigit()] if row else []
        if numbers and len(row) > 1 and row[1].strip().lower() not in skipped:
            codes.update(range(numbers[0], numbers[-1] + 1))
    return [str(code) for code in sorted(codes)]


def dyndns_services(files: Files) -> list[str]:
    """The services that 'ddclient_opn.py -l' lists, without running it."""
    names: set[str] = set()
    for path, data in files.items():
        if not path.startswith(DYNDNS_ACCOUNTS):
            continue
        for node in ast.walk(ast.parse(data)):
            if isinstance(node, ast.FunctionDef) and node.name == "known_services":
                names |= _collection(node)
            if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == "_services":
                names |= _collection(node)
    return sorted(names)


def _collection(tree: ast.AST) -> set[str]:
    """Keys of the dicts and items of the lists below a node."""
    items: list[ast.expr | None] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Dict):
            items += node.keys
        elif isinstance(node, ast.List):
            items += node.elts
    return {str(item.value) for item in items if isinstance(item, ast.Constant)}


def build_options(core: Files, plugins: Files, system: Files) -> dict[str, object]:
    options: dict[str, object] = {
        "countries": tab_column(core[COUNTRIES], 0),
        "dhcp_options": dhcp_options(core[DHCP_OPTIONS], with_unassigned=True),
        "dhcp_options6": dhcp_options(core[DHCP6_OPTIONS], with_unassigned=False),
        "dyndns_services": dyndns_services(plugins),
        "ha_sync_items": ha_sync_items(core | plugins),
        "ipsec_proposals": ipsec_proposals(core[PROPOSAL_FIELD].decode()),
        "kea_encodings_dhcp4": kea_encodings(core[KEA_OPTION_FIELD].decode(), "DHCPV4"),
        "kea_encodings_dhcp6": kea_encodings(core[KEA_OPTION_FIELD].decode(), "DHCPV6"),
        "locales": locales(core[SYSTEM_INC].decode()),
        "monit_conditions": php_lists(core[MONIT].decode(), "conditionPatterns"),
        "monit_service_tests": php_lists(core[MONIT].decode(), "serviceTestMapping"),
        "port_names": port_names(core[PORT_FIELD].decode()),
        "privileges": privileges(core | plugins),
        "protocols": protocols(system["protocols"].decode()),
        "system_groups": accounts(system["group"], system["GIDs"]),
        "system_users": accounts(system["master.passwd"], system["UIDs"]),
        "timezones": timezones(core[TIMEZONES]),
        "wireless_countries": wireless_countries(system["regdomain.xml"]),
        "wireless_domains": wireless_domains(system["regdomain.xml"]),
    }
    empty = [name for name, value in options.items() if not value]
    if empty:
        raise SyncError(f"nothing extracted for: {', '.join(empty)}")
    return options


def write_reference(tag: str, core: Files, plugins: Files, system: Files, target: Path) -> int:
    missing = [path for path in CORE_FILES if path not in core]
    if missing:
        raise SyncError(f"missing in opnsense/core {tag}: {', '.join(missing)}")
    models = collect_models(core, plugins)
    options = build_options(core, plugins, system)

    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        staged = Path(tmp) / "reference"
        for name, data in models.items():
            path = staged / "mvc_models" / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        (staged / "default_config.xml").write_bytes(core[DEFAULT_CONFIG])
        (staged / "options.json").write_text(json.dumps(options, indent=2) + "\n")
        (staged / "VERSION").write_text(f"{tag}\n")

        shutil.rmtree(target / "mvc_models", ignore_errors=True)
        for item in staged.iterdir():
            item.replace(target / item.name)
    return len(models)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", help="OPNsense tag (default: OPNSENSE_VERSION in version.py)")
    parser.add_argument("--core", type=Path, help="local opnsense/core checkout of that tag")
    parser.add_argument("--plugins", type=Path, help="local opnsense/plugins checkout of that tag")
    parser.add_argument(
        "--system", type=Path, help=f"directory with local copies of {', '.join(SYSTEM_FILES)}"
    )
    args = parser.parse_args(argv)
    tag: str = args.tag or pinned_version()

    def load(repo: str, checkout: Path | None) -> Files:
        return read_checkout(checkout, tag) if checkout else read_tarball(repo, tag)

    try:
        core = load("opnsense/core", args.core)
        plugins = load("opnsense/plugins", args.plugins)
        release = ".".join(tag.split(".")[:2])
        system = {
            name: (args.system / name).read_bytes()
            if args.system
            else download(url.format(tag=tag, release=release))
            for name, url in SYSTEM_FILES.items()
        }
        count = write_reference(tag, core, plugins, system, REFERENCE_DIR)
    except (SyncError, OSError, tarfile.TarError, etree.XMLSyntaxError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(f"opnsense_reference/ updated to {tag}: {count} models")
    return 0


if __name__ == "__main__":
    sys.exit(main())
