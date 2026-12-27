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
from .layout import EMBEDDED, SECTIONS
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
_HAPROXY_JOBS = {
    "syncCerts": "haproxy cert_sync_bulk",
    "reloadService": "haproxy reload",
    "restartService": "haproxy restart",
}


def prepare(document: Document) -> list[Issue]:
    issues = _users_and_groups(document)
    _name_servers(document)
    _time_servers(document)
    _ppp_devices(document)
    _delegated_prefixes(document)
    _isc_dhcp6(document)
    _radius_proxy(document)
    embedded = _embedded_lists(document)
    issues += _plugin_passwords(document)
    acl = document["Legacy/Miniupnpd"]
    if len(rules := acl["permuser"].splitlines()) > 8:  # the form shows eight unless told so
        acl.values["num_permuser"] = str(len(rules))
    for test in document.items("Monit/Monit", "test"):
        test.values.setdefault("type", condition_type(test["condition"]))
    _numbers(document)
    _identifiers(document)
    for item, field, entries in embedded:
        item.values[field] = ",".join(entry.key for entry in entries)
    _cron_jobs(document)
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
        # '*' matches no password, but the account exists and SSH keys work
        user.values["password"] = _bcrypt(document, user["name"], user["password"]) or "*"
    if not any(user["name"] == "root" for user in users.items("user")):
        issues.append(Issue(("system", "users"), "the user 'root' has to be defined"))
    for owner, field in ((groups.items("group"), "gid"), (users.items("user"), "uid")):
        _assign(owner, field, _FIRST_ID)
    return issues


def _bcrypt(document: Document, name: str, plain: str) -> str:
    if not plain or _HASH.fullmatch(plain):
        return plain
    # The salt only has to be unique. Deriving it from the password would help an attacker.
    raw = _salt(document, name)
    standard = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
    openbsd = "./ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
    salt = base64.b64encode(raw).decode().rstrip("=").translate(str.maketrans(standard, openbsd))
    secret = plain.encode()[:72]  # bcrypt never looked further, newer versions refuse
    return bcrypt.hashpw(secret, f"$2y$11${salt}".encode()).decode()


def _salt(document: Document, name: str) -> bytes:
    system = document["Legacy/System"]
    seed = f"{name}@{system['hostname']}.{system['domain']}".encode()
    return hashlib.sha256(b"opnsense-config-generator:" + seed).digest()[:16]


def _plugin_passwords(document: Document) -> list[Issue]:
    """Passwords that the web interface of a plugin hashes before it stores them."""
    issues = []
    for user in document.items("Caddy/Caddy", "reverseproxy.basicauth"):
        given = user["basicauthpass"]
        if given.startswith("$argon2"):
            user.values.setdefault("hash_algorithm", "argon2id")
        if user["hash_algorithm"] == "argon2id" and not _HASH.fullmatch(given):
            issues.append(user.issue("basicauthpass", "give the Argon2id hash or use bcrypt"))
        name = f"caddy:{user['basicauthuser']}"
        user.values["basicauthpass"] = _bcrypt(document, name, given)
    maltrail = document["Maltrail/General"]
    if (plain := maltrail.values.get("adminpassword")) and not re.fullmatch(r"[0-9a-f]{64}", plain):
        maltrail.values["adminpassword"] = hashlib.sha256(plain.encode()).hexdigest()
    tor = document["Tor/General"]
    if plain := tor["control_port_password"]:
        tor.values["control_port_password_hashed"] = _tor_hash(plain, _salt(document, "tor")[:8])
    return issues


def _tor_hash(plain: str, salt: bytes) -> str:
    """'tor --hash-password': the iterated and salted S2K of RFC 2440 over 64 KiB."""
    text = salt + plain.encode()
    digest = hashlib.sha1((text * (0x10000 // len(text) + 1))[:0x10000]).hexdigest()
    return f"16:{salt.hex()}60{digest}".upper()


def _radius_proxy(document: Document) -> None:
    """os-freeradius also writes these lines without a value, which FreeRADIUS refuses to read."""
    for server in document.items("Freeradius/Proxy", "homeservers.homeserver"):
        if not server["sourceip"]:
            server.values["sourceip"] = "::" if server["addresstype"] == "ipv6" else "0.0.0.0"
    for pool in document.items("Freeradius/Proxy", "homeserverpools.homeserverpool"):
        if not pool["virtualserver"]:
            pool.values["virtualserver"] = "default"  # the one that receives the requests


def _embedded_lists(document: Document) -> list[tuple[Item, str, list[Item]]]:
    """Moves the entries to the list where OPNsense keeps them, see layout.EMBEDDED."""
    result = []
    for (model, path), target in EMBEDDED.items():
        holder, _, field = path.partition(".")
        for item in document.items(model, holder):
            entries = item.lists.pop(field)
            document[model].lists.setdefault(target, []).extend(entries)
            result.append((item, field, entries))
    return result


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


def _isc_dhcp6(document: Document) -> None:
    """Interfaces that track a prefix are served unless the plugin is told not to."""
    interfaces = {i.key: i for i in document.items("Legacy/Interfaces", "interface")}
    for entry in document.items("Legacy/Dhcpdv6", "interface"):
        interface = interfaces.get(entry.key)
        if interface and interface["ipaddrv6"] == "track6" and not entry.on("enable"):
            entry.values["enable"] = "-1"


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


def _cron_jobs(document: Document) -> None:
    """Jobs that plugins only create when their settings are saved in the browser."""
    acme = document["AcmeClient/AcmeClient"]
    if acme.on("settings.enabled") and acme.on("settings.autoRenewal"):
        command = "acmeclient cron-auto-renew"
        job = _cron_job(document, acme, command, "AcmeClient certificate renewal")
        job.values["origin"] = "AcmeClient"
        acme.values["settings.UpdateCron"] = job.key
    haproxy = document["HAProxy/HAProxy"]
    for name, command in _HAPROXY_JOBS.items():
        if haproxy.on(f"maintenance.cronjobs.{name}"):
            job = _cron_job(document, haproxy, command, "Added by HAProxy plugin")
            job.values["origin"] = "HAProxy"
            haproxy.values[f"maintenance.cronjobs.{name}Cron"] = job.key
    for job in document.items("Cron/Cron", "jobs.job"):
        if job["command"] == "proxy fetchacls" and document["Proxy/Proxy"].lists:
            job.values["origin"] = "Proxy"
            document["Proxy/Proxy"].values["forward.acl.remoteACLs.UpdateCron"] = job.key


def _cron_job(document: Document, owner: Item, command: str, description: str) -> Item:
    """The job of the user for this command, or else a daily one."""
    cron = document["Cron/Cron"]
    jobs = cron.lists.setdefault("jobs.job", [])
    job = next((job for job in jobs if job["command"] == command), None)
    if job is None:
        spec = cron.spec.children["jobs"].children["job"]  # type: ignore[union-attr]
        assert isinstance(spec, NodeSpec)
        job = Item(spec, owner.location, key=str(uuid.uuid5(_NAMESPACE, command)))
        job.values.update(command=command, description=description)
        jobs.append(job)
        document.used.add("Cron/Cron")
    return job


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
    if any(network.on("enabled") for network in document.items("Tinc/Tinc", "networks.network")):
        add("tinc", "TincVPN", "none")
    if document["Openconnect/General"].on("enabled"):
        add("ocvpn", "OpenConnect")
    if document["Tayga/General"].on("enabled"):
        add("tayga", "Tayga")
    for group in document.items("Firewall/Group", "ifgroupentry"):
        add(group["ifname"], group["ifname"])
