"""services_dhcp.php, services_dhcp_edit.php and their DHCPv6 counterparts of os-isc-dhcp."""

import re
from collections.abc import Iterator

from ..document import Document, Item
from ..errors import Issue
from ..values import Address, Network, is_hostname, parse_address, parse_network
from .tools import require

_INTEGER = re.compile(r"(un)?signed integer (8|16|32)")
_QUOTED = re.compile(r'"[^"]*"')
_OCTETS = re.compile(r"[0-9a-f]{2}(:[0-9a-f]{2})*", re.IGNORECASE)


def check(document: Document) -> Iterator[Issue]:
    interfaces = {i.key: i for i in document.items("Legacy/Interfaces", "interface")}
    for server in document.items("Legacy/Dhcpd", "interface"):
        interface = interfaces.get(server.key)
        network = _network(interface, "ipaddr", "subnet") if interface else None
        if server.on("enable") and network is None:
            yield server.issue("enable", f"'{server.key}' has no static IPv4 address")
        yield from _common(server)
        yield from _server4(document, server, network)
    for server in document.items("Legacy/Dhcpdv6", "interface"):
        interface = interfaces.get(server.key)
        yield from _common(server)
        yield from _server6(server, interface)


def _network(interface: Item, address: str, prefix: str) -> Network | None:
    return parse_network(f"{interface[address]}/{interface[prefix]}")


def _common(server: Item) -> Iterator[Issue]:
    yield from _lease(server)
    for option in server.items("numberoptions.item"):
        if not _valid_option(option["type"], option["value"]):
            yield option.issue("value", f"'{option['value']}' is no {option['type']}")


def _lease(item: Item) -> Iterator[Issue]:
    longest, usual = item["maxleasetime"], item["defaultleasetime"]
    if longest and int(longest) <= int(usual or 0):
        yield item.issue("maxleasetime", "has to be higher than defaultleasetime")
    if "ddnsdomainkey" in item.spec.children:
        for field, other in (
            ("ddnsdomainkey", "ddnsdomainkeyname"),
            ("ddnsdomainkeyname", "ddnsdomainkey"),
        ):
            if item[other]:
                yield from require(item, f"with {other}", field)


def _valid_option(kind: str, value: str) -> bool:
    if match := _INTEGER.fullmatch(kind):
        size = 2 ** int(match[2])
        low, high = (0, size - 1) if match[1] else (-size // 2, size // 2 - 1)
        return re.fullmatch(r"-?[0-9]+", value) is not None and low <= int(value) <= high
    match kind:
        case "text":
            return '"' not in value
        case "string":
            return bool(_QUOTED.fullmatch(value) or _OCTETS.fullmatch(value))
        case "boolean":
            return value in ("true", "false", "on", "off")
        case _:
            address = parse_address(value)
            return address.version == 4 if address else is_hostname(value)


def _range(item: Item) -> tuple[Address, Address] | None:
    first, last = parse_address(item["range.from"]), parse_address(item["range.to"])
    return (first, last) if first and last else None


def _server4(document: Document, server: Item, network: Network | None) -> Iterator[Issue]:
    if server.on("omapi"):
        yield from require(server, "for omapi", "omapiport")
    virtual = [
        vip for vip in document.items("Interfaces/Vip", "vip") if vip["interface"] == server.key
    ]
    reachable = [n for vip in virtual if (n := _network(vip, "subnet", "subnet_bits"))]
    if network:
        reachable.append(network)
    used: list[tuple[Address, Address]] = []
    for item in (server, *server.items("pool")):
        yield from _lease(item) if item is not server else ()
        yield from _gateway(item, reachable)
        if not (ends := _range(item)):
            continue
        first, last = ends
        if int(first) > int(last):
            yield item.issue("range.to", "is lower than the start of the range")
        elif network and server.on("enable"):
            if first not in network or last not in network:
                yield item.issue("range.from", f"the range is not part of {network}")
            elif first == network.network_address:
                yield item.issue("range.from", f"'{first}' is the address of the network")
            elif last == network.broadcast_address:
                yield item.issue("range.to", f"'{last}' is the broadcast address")
        for start, end in used:
            if int(first) <= int(end) and int(start) <= int(last):
                yield item.issue("range.from", f"overlaps with the range {start} - {end}")
        used.append(ends)
        for vip in virtual:
            address = parse_address(vip["subnet"])
            if address and address.version == 4 and int(first) <= int(address) <= int(last):
                yield item.issue("range.from", f"the range contains the virtual IP {address}")
    yield from _reservations4(server, network, reachable)


def _gateway(item: Item, reachable: list[Network]) -> Iterator[Issue]:
    address = parse_address(item["gateway"])
    if address and reachable and not any(address in network for network in reachable):
        yield item.issue("gateway", f"'{address}' is not in a network of the interface")


def _reservations4(
    server: Item, network: Network | None, reachable: list[Network]
) -> Iterator[Issue]:
    seen = set()
    for reservation in server.items("staticmap"):
        yield from _lease(reservation)
        yield from _gateway(reservation, reachable)
        if not (reservation["mac"] or reservation["cid"]):
            yield reservation.issue("mac", "needs mac or cid")
        for field in ("mac", "cid"):
            value = reservation[field].lower()
            if value and (field, value) in seen:
                yield reservation.issue(field, f"'{reservation[field]}' is used twice")
            seen.add((field, value))
        address = parse_address(reservation["ipaddr"])
        if address and network and address not in network:
            yield reservation.issue("ipaddr", f"'{address}' is not part of {network}")
        if not address and server.on("staticarp"):
            yield from require(reservation, "for staticarp", "ipaddr")


def _server6(server: Item, interface: Item | None) -> Iterator[Issue]:
    tracking = interface is not None and interface["ipaddrv6"] == "track6"
    network = None if tracking or not interface else _network(interface, "ipaddrv6", "subnetv6")
    if server.on("enable") and not (network or tracking):
        yield server.issue("enable", f"'{server.key}' has no static or tracked IPv6 address")
    if bool(server["range.from"]) != bool(server["range.to"]):
        yield server.issue("range.from", "a range needs both ends")
    ends = _range(server)
    if ends:
        first, last = ends
        if int(first) > int(last):
            yield server.issue("range.to", "is lower than the start of the range")
        elif network and (first not in network or last not in network):
            yield server.issue("range.from", f"the range is not part of {network}")
    seen = set()
    for reservation in server.items("staticmap"):
        for field in ("duid", "hostname"):
            value = reservation[field].lower()
            if value and (field, value) in seen:
                yield reservation.issue(field, f"'{reservation[field]}' is used twice")
            seen.add((field, value))
        address = parse_address(reservation["ipaddrv6"])
        if address and ends and int(ends[0]) <= int(address) <= int(ends[1]):
            yield reservation.issue("ipaddrv6", f"'{address}' is part of the dynamic range")
