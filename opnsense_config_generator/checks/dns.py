"""Unbound, Dnsmasq, BIND and dnscrypt-proxy."""

import re
from collections import Counter, defaultdict
from collections.abc import Iterator

from ..document import Document, Item
from ..errors import Issue
from ..values import is_hostname, is_number, parse_address, parse_network

# more than a host name: _service._tcp, 0/25 (RFC 2317)
_DNS_NAME = re.compile(r"(\*|[A-Za-z0-9_/-]{1,63})(\.[A-Za-z0-9_/-]{1,63})*\.?")
# record types whose owner has to be a host name, named refuses the zone otherwise (check-names)
_HOST_RECORDS = ("A", "AAAA", "MX")


def check(document: Document) -> Iterator[Issue]:
    yield from _ports(document)
    for blocklist in document.items("Unbound/Unbound", "dnsbl.blocklist"):
        networks = [parse_network(text) for text in blocklist.parts("source_nets")]
        if len({(net.version, net.prefixlen) if net else None for net in networks}) > 1:
            message = "all networks need the same prefix length and address family"
            yield blocklist.issue("source_nets", message)
    yield from _forwarders(document.items("Unbound/Unbound", "dots.dot"))
    yield from _dnsmasq_hosts(document.items("Dnsmasq/Dnsmasq", "hosts"))
    yield from _dnscrypt(document["Dnscryptproxy/General"])
    yield from _bind_zones(document)


def _ports(document: Document) -> Iterator[Issue]:
    """The 'dns_ports' that OPNsense compares, see the *_services() functions in plugins.inc.d."""
    unbound = document["Unbound/Unbound"]
    dnsmasq = document["Dnsmasq/Dnsmasq"]
    bind = document["Bind/General"]
    dnscrypt = document["Dnscryptproxy/General"]
    everywhere = "0.0.0.0" in bind.parts("listenv4") and "::" in bind.parts("listenv6")
    listeners = [address.rpartition(":")[2] for address in dnscrypt.parts("listen_addresses")]
    services = (  # name, model, switch, field with the port, own ports, ports others must avoid
        ("Unbound", unbound, "general.enabled", "general.port", [unbound["general.port"]], True),
        ("Dnsmasq", dnsmasq, "enable", "port", [dnsmasq["port"] or "53"], True),
        ("BIND", bind, "enabled", "port", [bind["port"]], everywhere),
        ("dnscrypt-proxy", dnscrypt, "enabled", "listen_addresses", listeners, True),
    )
    active = [service for service in services if service[1].on(service[2])]
    for name, model, _, field, ports, _ in active:
        for other, _, _, _, taken, reported in active:
            clash = sorted((set(ports) & set(taken)) - {"0"})
            if other != name and reported and clash:
                yield model.issue(field, f"port {clash[0]} is already used by {other}")


def _forwarders(entries: list[Item]) -> Iterator[Issue]:
    """dot.conf writes one forward-zone per type, unbound ignores the second one."""
    first: dict[str, Item] = {}
    for entry in entries:
        if entry.on("enabled"):
            zone = entry["domain"].rstrip(".").lower()
            if first.setdefault(zone, entry)["type"] != entry["type"]:
                message = f"'{zone or '.'}' cannot be forwarded with and without TLS"
                yield entry.issue("type", message)


def _dnscrypt(general: Item) -> Iterator[Issue]:
    addresses = general.parts("listen_addresses")
    for address in addresses:
        host, _, port = address.rpartition(":")
        if host == "0.0.0.0" and f"[::]:{port}" in addresses:
            message = "0.0.0.0 and [::] exclude each other, either one listens on both families"
            yield general.issue("listen_addresses", message)


def _dnsmasq_hosts(hosts: list[Item]) -> Iterator[Issue]:
    def leased(host: Item) -> bool:
        return bool(host["hwaddr"] or host["client_id"])

    addresses = Counter(ip for host in hosts if leased(host) for ip in host.parts("ip"))
    names = {".".join(filter(None, (host["host"], host["domain"]))) for host in hosts}
    aliases = Counter(name for host in hosts for name in host.parts("cnames"))
    for host in hosts:
        if leased(host):
            if not (host["host"] or host["ip"]):
                yield host.issue("host", "a reservation needs a host name or an address")
            if host["host"] == "*":
                yield host.issue("host", "'*' is not possible in a reservation")
            if sum(":" not in ip for ip in host.parts("ip")) > 1:
                yield host.issue("ip", "a reservation can only have one IPv4 address")
            for ip in host.parts("ip"):
                if addresses[ip] > 1 and not ip.startswith("::"):
                    yield host.issue("ip", f"'{ip}' is used in two reservations")
        elif not (host["host"] and host["ip"]):
            yield host.issue("host", "needs host and ip, or hwaddr / client_id for a reservation")
        for name in host.parts("cnames"):
            if aliases[name] > 1 or name in names:
                yield host.issue("cnames", f"'{name}' is already defined")


def _bind_zones(document: Document) -> Iterator[Issue]:
    """named refuses to load a broken zone and only says so in its log."""
    zones = [zone for zone in document.items("Bind/Domain", "domains.domain") if zone.on("enabled")]
    names = Counter(zone["domainname"].lower() for zone in zones)
    records = defaultdict(list)
    for record in document.items("Bind/Record", "records.record"):
        records[record["domain"]].append(record)  # the template ignores 'enabled'
    for zone in zones:
        if names[zone["domainname"].lower()] > 1:
            yield zone.issue("domainname", f"zone '{zone['domainname']}' is defined twice")
        match zone["type"]:
            case "primary":
                yield from _primary_zone(zone, records[zone.key])
            case "secondary" if not zone["primaryip"]:
                yield zone.issue("primaryip", "is required for a secondary zone")
            case "forward" if not zone["forwardserver"]:
                yield zone.issue("forwardserver", "is required for a forward zone")
        key = [zone[f] for f in ("transferkeyalgo", "transferkeyname", "transferkey")]
        if zone["type"] == "secondary" and any(key) and not all(key):
            message = "transferkey, transferkeyname and transferkeyalgo belong together"
            yield zone.issue("transferkey", message)


def _primary_zone(zone: Item, records: list[Item]) -> Iterator[Issue]:
    origin = zone["domainname"].rstrip(".").lower()

    def absolute(name: str) -> str:
        if name in ("", "@"):
            return origin
        return name[:-1].lower() if name.endswith(".") else f"{name.lower()}.{origin}"

    if not is_number(zone["serial"], 0, 2**32 - 1):
        yield zone.issue("serial", "a number is required, increase it with every change")
    types = defaultdict(set)
    for record in records:
        types[absolute(record["name"])].add(record["type"])
    if "NS" not in types[origin]:
        yield zone.issue("domainname", f"zone '{origin}' has no NS record for '@'")

    def in_zone(name: str) -> bool:
        return f".{name}".endswith(f".{origin}")

    for record in records:
        name, value, target = absolute(record["name"]), record["value"], absolute(record["value"])
        if problem := _record_name(record["type"], record["name"]):
            yield record.issue("name", problem)
        elif not in_zone(name):
            yield record.issue("name", f"'{name}' is outside of the zone '{origin}'")
        elif record["type"] == "CNAME" and (len(types[name]) > 1 or name == origin):
            yield record.issue("name", f"'{name}' has a CNAME and other records")
        if problem := _record_value(record["type"], value):
            yield record.issue("value", problem)
        elif (
            record["type"] == "NS"
            and in_zone(target)
            and not types[target] & {"A", "AAAA"}
            and not _delegated(target, origin, types)
        ):
            yield record.issue("value", f"'{target}' has no A or AAAA record in the zone")


def _record_name(kind: str, name: str) -> str:
    if name in ("", "@"):
        return ""
    if not _DNS_NAME.fullmatch(name):
        return f"'{name}' is no valid DNS name"
    if kind in _HOST_RECORDS and name != "*" and not is_hostname(name.removeprefix("*.")):
        return f"'{name}' is no host name, as records of type {kind} need"
    return ""


def _record_value(kind: str, value: str) -> str:
    """What is wrong with the value; '' for the types that are not checked."""
    if kind in ("A", "AAAA"):
        address = parse_address(value)
        if address is None or address.version != (4 if kind == "A" else 6):
            return f"'{value}' is no address for type {kind}"
    if kind in ("CNAME", "DNAME") and value != "@" and not _DNS_NAME.fullmatch(value):
        return f"'{value}' is no valid DNS name"
    if kind == "MX":
        priority, _, value = value.partition(" ")
        value = value.strip()
        if not is_number(priority, 0, 65535) or not value:
            return "expected a priority and a host name, for example '10 mail.example.com.'"
        if value == ".":  # RFC 7505, no mail for this domain
            return ""
    if (
        kind in ("MX", "NS", "PTR")
        and value != "@"
        and (parse_address(value) or not is_hostname(value))
    ):
        return f"'{value}' is no host name"
    return ""


def _delegated(name: str, origin: str, types: dict[str, set[str]]) -> bool:
    """Whether the name belongs to a subdomain with its own name servers."""
    parent = name
    while parent != origin:
        if "NS" in types.get(parent, ()):
            return True
        parent = parent.partition(".")[2]
    return False
