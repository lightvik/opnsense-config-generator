"""Fills in what OPNsense or its web interface would choose: identifiers, numbers, hashes.

Everything is derived from the input, so the same YAML always gives the same config.xml.
"""

import base64
import hashlib
import json
import re
import uuid

import bcrypt

from .checks.services import condition_type
from .document import Document, Item
from .errors import Issue
from .layout import SECTIONS
from .reference import NodeSpec
from .references import leaves

_NAMESPACE = uuid.UUID("6ba7b810-9dad-11d1-80b4-00c04fd430c8")
_IDENTIFYING = (
    "name",
    "ifname",
    "tunable",
    "vlanif",
    "laggif",
    "bridgeif",
    "gifif",
    "greif",
    "cloneif",
    "domainname",
    "descr",
    "description",
)
DEFAULT_TIME_SERVERS = [f"{number}.opnsense.pool.ntp.org" for number in range(4)]
_HASH = re.compile(r"\$(2[aby]|5|6|argon2id?)\$.+")
_FIRST_ID = 2000  # OPNsense/Auth/FieldTypes/UidField.php
_ADMINS_GID = "1999"
_RENEWAL = "acmeclient cron-auto-renew"


def prepare(document: Document) -> list[Issue]:
    issues = _users_and_groups(document)
    _name_servers(document)
    _time_servers(document)
    _ppp_devices(document)
    _delegated_prefixes(document)
    for test in document.items("Monit/Monit", "test"):
        test.values.setdefault("type", condition_type(test["condition"]))
    _numbers(document)
    _identifiers(document)
    _certificate_renewal(document)
    _virtual_interfaces(document)
    return issues


def _users_and_groups(document: Document) -> list[Issue]:
    issues = []
    groups, users = document["Auth/Group"], document["Auth/User"]
    if not any(group["name"] == "admins" for group in groups.items("group")):
        admins = Item(groups.spec.children["group"], ("system", "groups"))  # type: ignore[arg-type]
        admins.values.update(
            name="admins", description="System Administrators", member="root", priv="page-all"
        )
        groups.lists.setdefault("group", []).insert(0, admins)
    for group in groups.items("group"):
        if group["name"] == "admins":
            group.values.setdefault("gid", _ADMINS_GID)
            group.values["scope"] = "system"
    for user in users.items("user"):
        if user["name"] == "root":
            user.values.setdefault("uid", "0")
            user.values["scope"] = "system"
        if not user["password"] and not user["authorizedkeys"]:
            issues.append(user.issue("name", "needs a password, authorized_keys or both"))
        user.values["password"] = _password(document, user)
    if not any(user["name"] == "root" for user in users.items("user")):
        issues.append(Issue(("system", "users"), "the user 'root' has to be defined"))
    for owner, field in ((groups.items("group"), "gid"), (users.items("user"), "uid")):
        _assign(owner, field, _FIRST_ID)
    return issues


def _password(document: Document, user: Item) -> str:
    plain = user["password"]
    if not plain:
        return "*"  # matches no password, but the account exists and SSH keys work
    if _HASH.fullmatch(plain):
        return plain
    # The salt only has to be unique. Deriving it from the password would help an attacker.
    system = document["Legacy/System"]
    seed = f"{user['name']}@{system['hostname']}.{system['domain']}".encode()
    raw = hashlib.sha256(b"opnsense-config-generator:" + seed).digest()[:16]
    standard = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
    openbsd = "./ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
    salt = base64.b64encode(raw).decode().rstrip("=").translate(str.maketrans(standard, openbsd))
    secret = plain.encode()[:72]  # bcrypt never looked further, newer versions refuse
    return bcrypt.hashpw(secret, f"$2y$11${salt}".encode()).decode()


def _name_servers(document: Document) -> None:
    system = document["Legacy/System"]
    servers = system.items("dns_servers")
    if servers:
        system.values["dnsserver"] = "\n".join(server["address"] for server in servers)
        for number, server in enumerate(servers[:8], 1):
            if server["gateway"]:
                system.values[f"dns{number}gw"] = server["gateway"]
                system.locations[f"dns{number}gw"] = server.locations["gateway"]


def _time_servers(document: Document) -> None:
    """ntpd runs when system.timeservers is set; its options refer to servers by name."""
    ntpd = document["Legacy/Ntpd"]
    servers = ntpd.items("servers")
    names = [server["address"] for server in servers]
    if "ntpd" not in document.sections and not document["Chrony/General"].on("enabled"):
        names = DEFAULT_TIME_SERVERS
    if names:
        document["Legacy/System"].values["timeservers"] = " ".join(names)
    for option in ("prefer", "iburst", "noselect", "pool"):
        chosen = [server["address"] for server in servers if server.on(option)]
        if chosen:
            ntpd.values["ispool" if option == "pool" else option] = " ".join(chosen)


def _ppp_devices(document: Document) -> None:
    links = document.items("Legacy/Ppps", "ppp")
    _assign(links, "ptpid", 0)
    for link in links:
        link.values.setdefault("if", link["type"] + link["ptpid"])


def _delegated_prefixes(document: Document) -> None:
    """Without these numbers dhcp6c would not ask for a prefix or not hand it on."""
    interfaces = document.items("Legacy/Interfaces", "interface")
    parents = set()
    for interface in interfaces:
        if interface["ipaddrv6"] in ("track6", "idassoc6"):
            parents.add(interface["track6-interface"])
            interface.values.setdefault("track6-prefix-id", "0")
    for interface in interfaces:
        if interface.key in parents and interface["ipaddrv6"] == "dhcp6":
            interface.values.setdefault("dhcp6-ia-pd-len", "0")


def _numbers(document: Document) -> None:
    for model in document.models.values():
        for item in model.walk():
            for path, entries in item.lists.items():
                spec = item.spec
                for part in path.split("."):
                    spec = spec.children[part]  # type: ignore[assignment]
                for name, field in leaves(spec):
                    match field.type:
                        case "AutoNumberField" | "OpenVPN.VPNIdField" | "SequenceField":
                            _assign(entries, name, int(field.text("MinimumValue") or 1))
                        case "ShaperNumberField":
                            _assign(entries, name, 10000)
                        case "Firewall.FilterSequenceField" | "Firewall.DNatSequenceField":
                            _sequence(entries, name)


def _assign(items: list[Item], field: str, first: int) -> None:
    """Smallest free number for every item that has none."""
    taken = {item.values[field] for item in items if field in item.values}
    number = first
    for item in items:
        if field in item.values:
            continue
        while str(number) in taken:
            number += 1
        item.values[field] = str(number)
        taken.add(str(number))


def _sequence(items: list[Item], field: str) -> None:
    """Keeps the order of the YAML file, leaving gaps for rules added later."""
    last = 0
    for item in items:
        last = int(item.values.setdefault(field, str(last + 100)))


def _identifiers(document: Document) -> None:
    for section in dict.fromkeys(section.model for section in SECTIONS):
        for item in document[section].walk():
            for path, entries in item.lists.items():
                used: dict[str, int] = {}
                for entry in entries:
                    if not entry.key:
                        entry.key = _uuid(section, path, entry, used)
                    for name, field in leaves(entry.spec):
                        if field.type == "UniqueIdField":
                            digest = uuid.UUID(entry.key).hex
                            entry.values[name] = f"{digest[:13]}.{int(digest[13:], 16) % 10**8:08}"
                        elif name == "refid" and name not in entry.values:
                            seed = f"{section}:{_label(entry)}".encode()
                            entry.values[name] = hashlib.sha1(seed).hexdigest()[:13]


def _uuid(model: str, path: str, item: Item, used: dict[str, int]) -> str:
    """Stable as long as the name or description is, or the content if there is neither."""
    label = _label(item)
    count = used[label] = used.get(label, 0) + 1
    suffix = f":{count}" if count > 1 else ""
    return str(uuid.uuid5(_NAMESPACE, f"{model}:{path}:{label}{suffix}"))


def _label(item: Item) -> str:
    label = next((item.values[f] for f in _IDENTIFYING if item.values.get(f)), None)
    return label or json.dumps(_content(item), sort_keys=True)


def _content(item: Item) -> dict[str, object]:
    # sequence numbers move when a rule is inserted further up
    values: dict[str, object] = {k: v for k, v in item.values.items() if k != "sequence"}
    return values | {path: [_content(e) for e in entries] for path, entries in item.lists.items()}


def _certificate_renewal(document: Document) -> None:
    """The cron job that the ACME plugin only creates when its settings are saved in the browser."""
    acme = document["AcmeClient/AcmeClient"]
    if not acme.on("settings.enabled") or not acme.on("settings.autoRenewal"):
        return
    cron = document["Cron/Cron"]
    jobs = cron.lists.setdefault("jobs.job", [])
    job = next((job for job in jobs if job["command"] == _RENEWAL), None)
    if job is None:
        spec = cron.spec.children["jobs"].children["job"]  # type: ignore[union-attr]
        assert isinstance(spec, NodeSpec)
        job = Item(spec, acme.location, key=str(uuid.uuid5(_NAMESPACE, _RENEWAL)))
        job.values.update(command=_RENEWAL, description="AcmeClient certificate renewal")
        jobs.append(job)
        document.used.add("Cron/Cron")
    job.values["origin"] = "AcmeClient"
    acme.values["settings.UpdateCron"] = job.key


def _virtual_interfaces(document: Document) -> None:
    """Entries that plugins_interfaces() adds at boot; rules can only refer to existing ones."""
    model = document["Legacy/Interfaces"]
    spec = model.spec.children["interface"]
    assert isinstance(spec, NodeSpec)

    def add(name: str, description: str, kind: str = "group", **values: str) -> None:
        item = Item(spec, model.location, key=name)
        item.values.update(
            {"if": name, "descr": description, "type": kind, "enable": "1", "virtual": "1"},
            internal_dynamic="1",
            **values,
        )
        model.lists.setdefault("interface", []).append(item)

    ipsec = document["IPsec/Swanctl"]
    if any(entry.on("enabled") for entry in ipsec.items("Connections.Connection")):
        add("enc0", "IPsec encapsulation", "none")
        for tunnel in ipsec.items("VTIs.VTI"):
            if tunnel.on("enabled"):
                label = re.sub(r"[^a-zA-Z_0-9]", "", tunnel["description"])
                add(f"ipsec{tunnel['reqid']}", label, "none", virtual="0")
    add("lo0", "Loopback", "none", ipaddr="127.0.0.1", subnet="8", ipaddrv6="::1", subnetv6="128")
    instances = document.items("OpenVPN/OpenVPN", "Instances.Instance")
    if any(instance.on("enabled") for instance in instances):
        add("openvpn", "OpenVPN (Group)")
    if document["Wireguard/General"].on("enabled"):
        add("wireguard", "WireGuard (Group)")
    for group in document.items("Firewall/Group", "ifgroupentry"):
        add(group["ifname"], group["ifname"])
