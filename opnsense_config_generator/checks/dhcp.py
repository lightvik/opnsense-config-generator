"""Kea, the DHCP server of Dnsmasq, DHCP relay and router advertisements."""

import re
from collections import Counter
from collections.abc import Iterator

from ..document import Document, Item
from ..errors import Issue
from ..reference import option_map
from ..values import Network, family, parse_address, parse_network


def check(document: Document) -> Iterator[Issue]:
    yield from _kea4(document)
    yield from _kea6(document)
    yield from _dnsmasq_ranges(document.items("Dnsmasq/Dnsmasq", "dhcp_ranges"))
    for option in document.items("Dnsmasq/Dnsmasq", "dhcp_options"):
        yield from _dnsmasq_option(option)
    yield from _relays(document)
    virtual = {
        (vip["interface"], vip["subnet"].lower()) for vip in document.items("Interfaces/Vip", "vip")
    }
    for entry in document.items("Radvd/Radvd", "entries"):
        yield from _router_advertisement(entry)
        source = entry["AdvRASrcAddress"]
        if source and (entry["interface"], source.lower()) not in virtual:
            yield entry.issue("AdvRASrcAddress", f"'{source}' is no virtual IP of this interface")


def _inside(address: str, network: str) -> bool:
    ip, net = parse_address(address), parse_network(network)
    return ip is not None and net is not None and ip.version == net.version and ip in net


def _pools(subnet: Item) -> Iterator[Issue]:
    for pool in filter(None, subnet["pools"].split("\n")):
        network = parse_network(pool)
        if network is not None:
            ends = [str(network.network_address), str(network.broadcast_address)]
        else:
            ends = [end.strip() for end in pool.split("-")]
        if not all(_inside(end, subnet["subnet"]) for end in ends):
            yield subnet.issue("pools", f"'{pool}' is not part of {subnet['subnet']}")


def _option_data(item: Item, version: int, prefix: str = "") -> Iterator[Issue]:
    """OPNsense/Kea/FieldTypes/KeaOptionDataField.php"""
    code, kind = item[f"{prefix}code"], item[f"{prefix}encoding"]
    field = f"{prefix}data"
    text = item[field]
    if not text:
        return
    allowed = option_map(f"kea_encodings_dhcp{version}").get(code, ())
    if kind != "hex" and kind not in allowed:
        choices = " or ".join(dict.fromkeys((*allowed, "hex")))
        yield item.issue(f"{prefix}encoding", f"option {code} requires {choices}")
        return
    parts = [part.strip() for part in text.split(",")]
    match kind:
        case "hex":
            valid = re.fullmatch(r"([0-9A-Fa-f]{2})+", text) is not None
        case "ipv4-address":
            valid = all(family(part) == "inet" and "/" not in part for part in parts)
        case "ipv6-address":
            valid = all(family(part) == "inet6" and "/" not in part for part in parts)
        case "uint8" | "uint16" | "uint32":
            valid = re.fullmatch(r"[0-9]+", text) is not None and int(text) < 2 ** int(kind[4:])
        case "int32":
            valid = re.fullmatch(r"-?[0-9]+", text) is not None and -(2**31) <= int(text) < 2**31
        case "boolean":
            valid = text.lower() in ("true", "false", "0", "1")
        case "string":
            valid = not re.search("['\"]", text)
        case _:
            valid = re.fullmatch(r"([a-zA-Z0-9-]+\.)*[a-zA-Z0-9-]+", text) is not None
    if not valid:
        yield item.issue(field, f"'{text}' does not fit the encoding '{kind}'")


def _one_identifier(reservation: Item, identifier: str) -> Iterator[Issue]:
    if bool(reservation[identifier]) == bool(reservation["hw_address"]):
        yield reservation.issue("hw_address", f"set either hw_address or {identifier}")


def _kea4(document: Document) -> Iterator[Issue]:
    for option in document.items("Kea/KeaDhcpv4", "options.option"):
        yield from _option_data(option, 4)
        yield from _option_data(option, 4, "match_")
    listening = document["Kea/KeaDhcpv4"].parts("general.interfaces")
    for subnet in document.items("Kea/KeaDhcpv4", "subnets.subnet4"):
        yield from _pools(subnet)
        yield from _option_data(subnet, 4, "match_")
        if subnet["interface"] and subnet["interface"] not in listening:
            yield subnet.issue("interface", f"'{subnet['interface']}' is not in 'interfaces'")
    for reservation in document.items("Kea/KeaDhcpv4", "reservations.reservation"):
        yield from _one_identifier(reservation, "client_id")
        found = document.find("Kea/KeaDhcpv4", "subnets.subnet4", reservation["subnet"])
        address = reservation["ip_address"]
        if found and address and not _inside(address, found["subnet"]):
            yield reservation.issue("ip_address", f"'{address}' is not part of {found['subnet']}")


def _kea6(document: Document) -> Iterator[Issue]:
    for option in document.items("Kea/KeaDhcpv6", "options.option"):
        yield from _option_data(option, 6)
        yield from _option_data(option, 6, "match_")
    listening = document["Kea/KeaDhcpv6"].parts("general.interfaces")
    subnets = document.items("Kea/KeaDhcpv6", "subnets.subnet6")
    dynamic = Counter(s["interface"] for s in subnets if s.on("dynamic_prefix"))
    for subnet in subnets:
        if subnet["interface"] not in listening:
            yield subnet.issue("interface", f"'{subnet['interface']}' is not in 'interfaces'")
        if subnet.on("dynamic_prefix"):
            for field in ("subnet", "pools"):
                if subnet[field]:
                    yield subnet.issue(field, "has to be empty with a dynamic prefix")
            if dynamic[subnet["interface"]] > 1:
                message = f"'{subnet['interface']}' already has a dynamic prefix"
                yield subnet.issue("interface", message)
        elif not subnet["subnet"]:
            yield subnet.issue("subnet", "is required without a dynamic prefix")
        else:
            yield from _pools(subnet)
        if subnet.on("option_data_autocollect"):
            for field in ("option_data.dns_servers", "option_data.domain_search"):
                if subnet[field]:
                    yield subnet.issue(field, "has to be empty with option_data_autocollect")
    for reservation in document.items("Kea/KeaDhcpv6", "reservations.reservation"):
        yield from _reservation6(document, reservation)
    yield from _delegation_pools(document)


def _reservation6(document: Document, reservation: Item) -> Iterator[Issue]:
    yield from _one_identifier(reservation, "duid")
    address, prefix = reservation["ip_address"], reservation["prefix"]
    if not (address or prefix):
        yield reservation.issue("ip_address", "set ip_address, prefix or both")
    if reservation["hw_address"] and reservation["option"]:
        yield reservation.issue("option", "options require a duid")
    subnet = document.find("Kea/KeaDhcpv6", "subnets.subnet6", reservation["subnet"])
    if subnet is None:
        return
    if subnet.on("dynamic_prefix"):
        yield reservation.issue("subnet", "not possible in a subnet with a dynamic prefix")
        return
    if address and not _inside(address, subnet["subnet"]):
        yield reservation.issue("ip_address", f"'{address}' is not part of {subnet['subnet']}")
    inner, outer = parse_network(prefix), parse_network(subnet["subnet"])
    if inner and outer and (inner.version != outer.version or not inner.subnet_of(outer)):  # type: ignore[arg-type]
        yield reservation.issue("prefix", f"'{prefix}' is not part of {subnet['subnet']}")


def _delegation_pools(document: Document) -> Iterator[Issue]:
    pools = document.items("Kea/KeaDhcpv6", "pd_pools.pd_pool")
    usage = Counter(pool["subnet"] for pool in pools)
    seen: list[Network] = []
    for pool in pools:
        subnet = document.find("Kea/KeaDhcpv6", "subnets.subnet6", pool["subnet"])
        if subnet is not None and subnet.on("dynamic_prefix"):
            if usage[pool["subnet"]] > 1:
                yield pool.issue("subnet", "a dynamic prefix allows only one pool")
            for field in ("prefix", "prefix_len"):
                if pool[field]:
                    yield pool.issue(field, "has to be empty with a dynamic prefix")
            continue
        if not pool["prefix_len"]:
            yield pool.issue("prefix_len", "is required")
            continue
        if int(pool["prefix_len"]) > int(pool["delegated_len"]):
            yield pool.issue("delegated_len", "cannot be shorter than prefix_len")
        network = parse_network(f"{pool['prefix']}/{pool['prefix_len']}")
        if network is None or network.network_address != parse_address(pool["prefix"]):
            yield pool.issue("prefix", "is no network address for this prefix_len")
            continue
        if any(network.overlaps(other) for other in seen):
            yield pool.issue("prefix", "overlaps with another pool")
        seen.append(network)


_ROUTER_MODES = (
    {"ra-names", "slaac"},
    {"ra-names", "ra-stateless"},
    {"slaac", "ra-stateless"},
    {"ra-names", "slaac", "ra-stateless"},
)


def _dnsmasq_ranges(ranges: list[Item]) -> Iterator[Issue]:
    domain_types: dict[str, set[str]] = {}
    for entry in ranges:
        if entry["domain"]:
            domain_types.setdefault(entry["domain"], set()).add(entry["domain_type"])
    for entry in ranges:
        start, end = entry["start_addr"], entry["end_addr"]
        version6, static = ":" in start, "static" in entry.parts("mode")
        if entry["domain"]:
            if entry["domain_type"] == "range" and not end:
                yield entry.issue("end_addr", "is required for domain_type 'range'")
            if entry["domain_type"] == "interface" and not entry["interface"]:
                yield entry.issue("interface", "is required for domain_type 'interface'")
            if len(domain_types[entry["domain"]]) > 1:
                message = f"'{entry['domain']}' is used with both domain types"
                yield entry.issue("domain", message)
        if end and version6 != (":" in end):
            yield entry.issue("end_addr", "does not match the address family of start_addr")
        if entry["constructor"]:
            if not version6:
                yield entry.issue("constructor", "is only possible for IPv6")
            elif not start.startswith("::") or (end and not end.startswith("::")):
                yield entry.issue("start_addr", "a constructor needs partial addresses like ::1")
        if entry["prefix_len"] and not version6:
            yield entry.issue("prefix_len", "is only possible for IPv6, use subnet_mask")
        if static:
            for field in ("end_addr", "subnet_mask"):
                if entry[field]:
                    yield entry.issue(field, "has to be empty for mode 'static'")
        elif not end and not version6:
            yield entry.issue("end_addr", "is required")
        modes = set(entry.parts("ra_mode"))
        if modes and not entry["interface"]:
            yield entry.issue("interface", "is required for ra_mode")
        if modes and entry["prefix_len"] and int(entry["prefix_len"]) < 64:
            yield entry.issue("prefix_len", "has to be at least 64 for ra_mode")
        if len(modes) > 1 and modes not in _ROUTER_MODES:
            yield entry.issue("ra_mode", "these modes cannot be combined")


def _dnsmasq_option(option: Item) -> Iterator[Issue]:
    if bool(option["option"]) == bool(option["option6"]):
        yield option.issue("option", "set either option or option6")
    if option["type"] == "match" and not option["set_tag"]:
        yield option.issue("set_tag", "is required for type 'match'")
    values = [value.strip() for value in option["value"].split(",") if value.strip()]
    for value in values:
        if option["option"] in map(str, range(3, 12)) and family(value) != "inet":
            yield option.issue("value", f"'{value}' is no IPv4 address")
        if option["option6"] in ("22", "23", "31", "34"):
            bare = value.removeprefix("[").removesuffix("]")
            if family(bare) != "inet6" or value != f"[{bare}]":
                yield option.issue("value", f"'{value}' has to be an IPv6 address in [brackets]")


def _relays(document: Document) -> Iterator[Issue]:
    families: dict[str, str] = {}
    for destination in document.items("DHCRelay/DHCRelay", "destinations"):
        found = {family(server) for server in destination.parts("server")}
        if len(found) > 1:
            yield destination.issue("server", "all servers need the same address family")
        families[destination.key] = min(found)
    relays = document.items("DHCRelay/DHCRelay", "relays")

    def key(relay: Item) -> tuple[str, str]:
        return relay["interface"], families.get(relay["destination"], "")

    count = Counter(key(relay) for relay in relays)
    for relay in relays:
        if count[key(relay)] > 1:
            yield relay.issue("interface", f"'{relay['interface']}' already has a relay")


def _router_advertisement(entry: Item) -> Iterator[Issue]:
    if entry["Base6Interface"] and entry["Base6Interface"] == entry["interface"]:
        yield entry.issue("Base6Interface", "cannot be the interface itself")
    network = parse_network(entry["nat64prefix"])
    if network and network.prefixlen not in (32, 40, 48, 56, 64, 96):
        yield entry.issue("nat64prefix", "the prefix length has to be 32, 40, 48, 56, 64 or 96")
    longest = int(entry["MaxRtrAdvInterval"])
    if int(entry["MinRtrAdvInterval"]) > longest * 3 // 4:
        yield entry.issue("MinRtrAdvInterval", f"cannot be greater than {longest * 3 // 4}")
    lifetime = entry["AdvDefaultLifetime"]
    if entry.filled("AdvDefaultLifetime") and not longest <= int(lifetime) <= 9000:
        yield entry.issue("AdvDefaultLifetime", f"has to be between {longest} and 9000")
