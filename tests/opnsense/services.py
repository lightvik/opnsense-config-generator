"""Renders the configd templates of OPNsense and lets the services check the result."""

import json
import re
import subprocess
import sys
import tomllib
from collections.abc import Callable
from pathlib import Path
from xml.etree import ElementTree

import yaml

sys.path.insert(0, "/usr/local/opnsense/service")
from modules.config import Config  # noqa: E402
from modules.template import Template  # noqa: E402

UNBOUND = """server:
  chroot: ""
  include: /var/unbound/advanced.conf
  include: /var/unbound/private_domains.conf
include: /usr/local/etc/unbound.opnsense.d/*.conf
"""


SCRIPTS = "/usr/local/opnsense/scripts"
ETC = "/usr/local/etc"
# what Debian does not build into nginx
NGINX_MODULES = (
    r"^load_module .*(naxsi|mail|brotli_static|vhost_traffic_status).*$",
    r"^\s*(BasicRule|MainRule|CheckRule|DeniedUrl|SecRulesEnabled|SecRulesDisabled|LearningMode|"
    r"LibInjection\w*|vhost_traffic_status\w*|brotli_static)\b.*;$",
)


def output(*arguments: str, user: str = "") -> tuple[int, str]:
    if user:
        arguments = ("setpriv", f"--reuid={user}", "--clear-groups", *arguments)
    try:
        done = subprocess.run(arguments, capture_output=True, text=True, check=False, timeout=20)
    except subprocess.TimeoutExpired:
        return -1, "does not finish"
    return done.returncode, (done.stdout + done.stderr).strip()


def command(*arguments: str, user: str = "", wrong: str = "", harmless: str = "$^") -> None:
    """Prints what the program says if it fails or if a line matches 'wrong'."""
    code, text = output(*arguments, user=user)
    lines = [line for line in text.splitlines() if not re.search(harmless, line)]
    if wrong:
        lines = [line for line in lines if re.search(wrong, line)]
    if code or (wrong and lines):
        print(f"{arguments[0]}: " + "\n".join(lines or [text]))


def replace(path: str, *patterns: tuple[str, str]) -> None:
    file = Path(path)
    text = file.read_text()
    for pattern, new in patterns:
        text = re.sub(pattern, new, text, flags=re.MULTILINE)
    file.write_text(text)


def enabled(path: str) -> bool:
    return ElementTree.parse("/conf/config.xml").findtext(path) == "1"


def wireless(program: str, *arguments: str) -> None:
    """Without the adapter the program stops right after it has read its file."""
    done = subprocess.run((program, *arguments), capture_output=True, text=True, check=False)
    lines = (done.stdout + done.stderr).splitlines()
    problems = [line for line in lines if "Line " in line or "configuration" in line]
    problems = [line for line in problems if "DEPRECATED" not in line]
    if problems:
        print(f"{arguments[-1]}: {'; '.join(problems)}")


template = Template("/")
template.set_config(Config("/conf/config.xml").get())
for module in template.list_modules():
    try:
        template._generate(module.replace("/", "."))
    except Exception as error:
        print(f"template {module}: {error}")


def bind() -> None:
    Path(f"{ETC}/namedb/dnsbl.inc").touch()  # downloaded by 'bind dnsblcron'
    command("named-checkconf", "-z", f"{ETC}/namedb/named.conf")


def unbound() -> None:
    Path("/tmp/unbound.conf").write_text(UNBOUND)
    command("unbound-checkconf", "/tmp/unbound.conf")


def haproxy() -> None:
    file = f"{ETC}/haproxy.conf.staging"
    output("sh", f"{SCRIPTS}/OPNsense/HAProxy/setup.sh")
    for line in Path(file).read_text().splitlines():
        if "# ERROR:" in line or "WITH ERRORS" in line or "ERROR FILE INVALID" in line:
            print(f"haproxy.conf: {line.strip()}")
    # OPNsense uses HAProxy 3.2, Debian has 3.0
    replace(file, (r"^.*tune\.lua\.bool-sample-conversion.*$", ""), (r"\btype ipv4\b", "type ip"))
    command("haproxy", "-c", "-f", file, wrong=r"WARNING|ALERT")


def nginx() -> None:
    output("php", f"{SCRIPTS}/nginx/setup.php")
    file = f"{ETC}/nginx/nginx.conf"
    replace(file, *((pattern, "") for pattern in NGINX_MODULES))
    replace(file, ("/usr/local/libexec/nginx/", "/usr/lib/nginx/modules/"))
    Path(f"{ETC}/nginx/opnsense_http_vhost_plugins/vts.conf").unlink(missing_ok=True)
    # the addresses of the example do not exist here
    replace(
        file, (r"^(\s*listen\s+)[^;\s]*:(\d+)", r"\1\2"), ("^error_log .*", "error_log stderr;")
    )
    command("nginx", "-t", "-c", file)


def squid() -> None:
    output("sh", f"{SCRIPTS}/proxy/setup.sh")
    replace(f"{ETC}/squid/squid.conf", ("/usr/local/libexec/squid/", "/usr/lib/squid/"))
    command(
        "squid",
        *("-k", "parse", "-f", f"{ETC}/squid/squid.conf"),
        wrong="ERROR|FATAL|WARNING",
        # the first lists are downloaded later
        harmless="requires the use of Via|empty ACL|Can not open file .*/squid/acl/",
    )


def frr() -> None:
    command("vtysh", "-C", "-f", f"{ETC}/frr/frr.conf")


def freeradius() -> None:
    output("sh", f"{SCRIPTS}/Freeradius/setup.sh")
    replace(
        f"{ETC}/raddb/radiusd.conf", (r"/usr/local/lib/freeradius[-\w.]*", "/usr/lib/freeradius")
    )
    command("freeradius", "-d", f"{ETC}/raddb", "-C", "-l", "stdout", wrong="Error:")


def postfix() -> None:
    output("sh", f"{SCRIPTS}/OPNsense/Postfix/setup.sh")
    replace(f"{ETC}/postfix/main.cf", ("/usr/local/lib/postfix", "/usr/lib/postfix"))
    for option in ("-n", "-M"):  # main.cf, master.cf
        # the plugin still sets two obsolete parameters
        command(
            *("postconf", "-c", f"{ETC}/postfix", option),
            wrong="^postconf: ",
            harmless="will be removed",
        )


def rspamd() -> None:
    output("sh", f"{SCRIPTS}/rspamd/setup.sh")
    command("rspamadm", "configtest", "-c", f"{ETC}/rspamd/rspamd.conf", wrong="error|cannot")


def stunnel() -> None:
    output("php", f"{SCRIPTS}/stunnel/generate_certs.php")
    code, text = output("stunnel", f"{ETC}/stunnel/stunnel.conf")
    problems = [line for line in text.splitlines() if line.startswith("[!]")]
    problems = [line for line in problems if "Binding service" not in line]
    if problems or not text:
        print(f"stunnel: {'; '.join(problems) or code}")


def tor() -> None:
    output("sh", f"{SCRIPTS}/tor/setup.sh")
    # the plugin itself writes an obsolete option
    command(
        *("tor", "--verify-config", "-f", f"{ETC}/tor/torrc"),
        user="_tor",
        wrong=r"\[(warn|err)\]",
        harmless="Scheduler",
    )


SERVICES: dict[str, Callable[[], None]] = {
    "bind/general/enabled": bind,
    "unboundplus/general/enabled": unbound,
    "HAProxy/general/enabled": haproxy,
    "Nginx/general/enabled": nginx,
    "proxy/general/enabled": squid,
    "quagga/general/enabled": frr,
    "freeradius/general/enabled": freeradius,
    "postfix/general/enabled": postfix,
    "Rspamd/general/enabled": rspamd,
    "Stunnel/general/enabled": stunnel,
    "tor/general/enabled": tor,
}
for path, check in SERVICES.items():
    if enabled(f"OPNsense/{path}"):
        check()

# files of services that Debian does not have: at least their syntax
READERS: dict[str, Callable[[str], object]] = {
    f"{ETC}/dnscrypt-proxy/dnscrypt-proxy.toml": tomllib.loads,
    f"{ETC}/telegraf.conf": tomllib.loads,
    f"{ETC}/ddclient.json": json.loads,
    f"{ETC}/crowdsec/opnsense/settings.json": json.loads,
    "/var/db/zerotier-one/local.conf": json.loads,
    f"{ETC}/cloudflared/config.yml": yaml.safe_load,
    f"{ETC}/tinc_deploy.xml": ElementTree.fromstring,
    "/var/ossec/etc/ossec.conf": ElementTree.fromstring,
}
for name, reader in READERS.items():
    text = Path(name).read_text() if Path(name).exists() else ""
    if text.strip():
        try:
            reader(text)
        except (ValueError, SyntaxError, yaml.YAMLError) as error:
            print(f"{name}: {error}")
for file in Path("/etc/rc.conf.d").iterdir():
    command("sh", "-n", str(file))
for version, name in (("-4", "dhcpd.conf"), ("-6", "dhcpdv6.conf")):
    if Path(f"/var/dhcpd/etc/{name}").exists():
        command("dhcpd", "-t", version, "-cf", f"/var/dhcpd/etc/{name}")
for file in Path("/var/etc").glob("hostapd_*.conf"):
    file.write_text(file.read_text().replace("driver=bsd", "driver=nl80211"))
    wireless("hostapd", str(file))
for file in Path("/var/etc").glob("wpa_supplicant_*.conf"):
    wireless("wpa_supplicant", "-i", "none", "-c", str(file))
