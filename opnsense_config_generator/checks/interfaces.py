"""Interfaces, the devices below them, virtual IPs and high availability."""

import ipaddress
import re
from collections import Counter
from collections.abc import Iterator

from ..document import Document, Item
from ..errors import Issue
from ..values import family, parse_address, parse_network

# plugins_devices() in plugins.inc: these get their addresses from the tunnel configuration
_TUNNEL = re.compile(r"(gif|gre|ipsec|ovpn[cs]|wg)[0-9]+")
_PPP_TYPES = ("ppp", "pppoe", "pptp", "l2tp")
# Vip.php: no CARP or proxy ARP without an Ethernet segment
_NO_LAYER_2 = re.compile(r"(lo|ipsec|l2tp|ppp|pppoe|pptp)[0-9]+")


def check(document: Document) -> Iterator[Issue]:
    interfaces = {item.key: item for item in document.items("Legacy/Interfaces", "interface")}
    ppp_types = {link["if"]: link["type"] for link in document.items("Legacy/Ppps", "ppp")}
    devices = Counter(item["if"] for item in interfaces.values())
    for interface in interfaces.values():
        if devices[interface["if"]] > 1:
            yield interface.issue("if", f"device '{interface['if']}' is assigned twice")
        yield from _addresses(interface)
        yield from _device_type(interface, ppp_types.get(interface["if"], ""))
        yield from _gateways(document, interface)
    yield from _prefix_delegation(interfaces)
    yield from _bridges(document, interfaces)
    yield from _laggs(document)
    yield from _vlans(document)
    yield from _tunnels(document)
    yield from _wireless(document)
    yield from _virtual_ips(document, interfaces)


def _addresses(interface: Item) -> Iterator[Issue]:
    for field, prefix, example in (
        ("ipaddr", "subnet", "192.0.2.1/24"),
        ("ipaddrv6", "subnetv6", "2001:db8::1/64"),
    ):
        static = family(interface[field])
        if static and not interface[prefix]:
            yield interface.issue(field, f"needs a prefix length, for example {example}")
        elif interface[prefix] and not static:
            yield interface.issue(prefix, f"requires an address in {interface.label(field)}")


def _device_type(interface: Item, ppp_type: str) -> Iterator[Issue]:
    device, type4, type6 = interface["if"], interface["ipaddr"], interface["ipaddrv6"]
    if interface.on("virtual"):
        return
    if _TUNNEL.fullmatch(device):
        for field in ("ipaddr", "ipaddrv6"):
            if interface[field]:
                yield interface.issue(field, f"device '{device}' brings its own addresses")
        return
    if ppp_type and type4 not in ("", ppp_type):
        yield interface.issue("ipaddr", f"device '{device}' requires '{ppp_type}'")
    elif not ppp_type and type4 in _PPP_TYPES:
        yield interface.issue("ipaddr", f"'{type4}' requires a device from 'ppps'")
    if type6 == "pppoev6" and ppp_type != "pppoe":
        yield interface.issue("ipaddrv6", "'pppoev6' requires a PPPoE device from 'ppps'")


def _gateways(document: Document, interface: Item) -> Iterator[Issue]:
    owner = {g["name"]: g for g in document.items("Routing/Gateways", "gateway_item")}
    for field, address, protocol in (
        ("gateway", "ipaddr", "inet"),
        ("gatewayv6", "ipaddrv6", "inet6"),
    ):
        gateway = owner.get(interface[field])
        if gateway is None:
            continue
        if gateway["interface"] != interface.key:
            message = f"'{gateway['name']}' belongs to interface '{gateway['interface']}'"
            yield interface.issue(field, message)
        elif gateway["ipprotocol"] != protocol:
            yield interface.issue(field, f"'{gateway['name']}' is not an {protocol} gateway")
        elif not family(interface[address]):
            yield interface.issue(field, f"requires a static address in {interface.label(address)}")


def _prefix_delegation(interfaces: dict[str, Item]) -> Iterator[Issue]:
    """Every interface needs a part of its own of the prefix, see DHCP6_Config_File_Basic()."""
    users: dict[tuple[str, str, str], str] = {}
    for name, interface in interfaces.items():
        type6 = interface["ipaddrv6"]
        if type6 == "dhcp6" and interface["dhcp6-prefix-id"]:
            parent, field, association = name, "dhcp6-prefix-id", interface["dhcp6_assoc_pd"]
        elif type6 in ("track6", "idassoc6"):
            parent, field = interface["track6-interface"], "track6-prefix-id"
            association = interface["track6_assoc_pd"]
            if not parent:
                yield interface.issue("track6-interface", f"is required for '{type6}'")
                continue
            if interfaces[parent]["ipaddrv6"] in ("", "track6", "idassoc6"):
                yield interface.issue("track6-interface", f"'{parent}' does not receive a prefix")
                continue
        else:
            continue
        number, size = interface[field], interfaces[parent]["dhcp6-ia-pd-len"]
        other = users.setdefault((parent, association, number), name)
        if other != name:
            yield interface.issue(field, f"{number} is already used by '{other}'")
        elif interfaces[parent]["ipaddrv6"] == "dhcp6" and int(number) >= 2 ** int(size or 0):
            label = interfaces[parent].label("dhcp6-ia-pd-len")
            message = f"{number} is outside of the prefix, '{parent}' needs a larger {label}"
            yield interface.issue(field, message)


def _bridges(document: Document, interfaces: dict[str, Item]) -> Iterator[Issue]:
    for bridge in document.items("Interfaces/Bridge", "bridged"):
        members = bridge.parts("members")
        if bridge["span"] in members:
            yield bridge.issue("span", "cannot be a member of the same bridge")
        for field in ("stp", "edge", "autoedge", "ptp", "autoptp", "static", "private"):
            for name in bridge.parts(field):
                if name not in members:
                    yield bridge.issue(field, f"'{name}' is not a member of the bridge")
        for name in members:
            if interfaces[name]["if"] == bridge["bridgeif"]:
                yield bridge.issue("members", f"'{name}' is the interface of the bridge itself")


def _laggs(document: Document) -> Iterator[Issue]:
    laggs = document.items("Interfaces/Lagg", "lagg")
    usage = Counter(device for lagg in laggs for device in lagg.parts("members"))
    assigned = {item["if"]: item.key for item in document.items("Legacy/Interfaces", "interface")}
    for lagg in laggs:
        for device in lagg.parts("members"):
            if usage[device] > 1:
                yield lagg.issue("members", f"'{device}' is a member of two laggs")
            if device in assigned:
                message = f"'{device}' is assigned to interface '{assigned[device]}'"
                yield lagg.issue("members", message)
        if lagg["primary_member"] and lagg["primary_member"] not in lagg.parts("members"):
            yield lagg.issue("primary_member", "is not one of the members")


def _vlans(document: Document) -> Iterator[Issue]:
    for vlan in document.items("Interfaces/Vlan", "vlan"):
        parent, name = vlan["if"], vlan["vlanif"]
        prefix = "qinq" if "vlan" in parent else "vlan"
        old_style = name == f"{parent}_vlan{vlan['tag']}"
        if not old_style and not re.fullmatch(rf"{prefix}0[0-9.]{{1,10}}", name):
            example = f"{prefix}0.1.{vlan['tag']}"
            yield vlan.issue("vlanif", f"'{name}' has to look like '{example}'")
        elif name == parent:
            yield vlan.issue("if", "a VLAN cannot be its own parent")


def _tunnels(document: Document) -> Iterator[Issue]:
    for model, path in (("Interfaces/Gif", "gif"), ("Interfaces/Gre", "gre")):
        for tunnel in document.items(model, path):
            if bool(tunnel["if"]) == bool(tunnel["ipaddr"]):
                yield tunnel.issue("if", "set either local_interface or local_address")
            for local, remote in (
                ("ipaddr", "remote-addr"),
                ("tunnel-local-addr", "tunnel-remote-addr"),
            ):
                ours, theirs = family(tunnel[local]), family(tunnel[remote])
                if ours and theirs and ours != theirs:
                    message = f"does not match the address family of {tunnel.label(local)}"
                    yield tunnel.issue(remote, message)
    for vxlan in document.items("Interfaces/VxLan", "vxlan"):
        group, remote, device = vxlan["vxlangroup"], vxlan["vxlanremote"], vxlan["vxlandev"]
        if bool(group) == bool(remote):
            yield vxlan.issue("vxlanremote", "set either vxlanremote or vxlangroup")
        elif group and not device:
            yield vxlan.issue("vxlandev", "is required for a multicast group")
        elif remote and device:
            yield vxlan.issue("vxlandev", "only applies to a multicast group")


def _wireless(document: Document) -> Iterator[Issue]:
    clones = document.items("Interfaces/Wlan", "clone")
    common = Counter(clone["if"] for clone in clones if clone.on("use_common"))
    for clone in clones:
        if common[clone["if"]] != 1:
            message = f"exactly one entry for '{clone['if']}' has to set this"
            yield clone.issue("use_common", message)


def _virtual_ips(document: Document, interfaces: dict[str, Item]) -> Iterator[Issue]:
    entries = document.items("Interfaces/Vip", "vip")
    carp = [vip for vip in entries if vip["mode"] == "carp"]
    vhids = Counter((vip["interface"], vip["vhid"]) for vip in carp)

    def scope(vip: Item) -> tuple[str, str]:
        local = vip["subnet"].lower().startswith("fe80:")
        return vip["subnet"], vip["interface"] if local else ""

    addresses = Counter(scope(vip) for vip in entries)
    static = {item["ipaddr"] for item in interfaces.values()}
    static |= {item["ipaddrv6"] for item in interfaces.values()}
    for vip in entries:
        mode, vhid = vip["mode"], (vip["interface"], vip["vhid"])
        device = interfaces[vip["interface"]]["if"]
        if addresses[scope(vip)] > 1:
            yield vip.issue("subnet", f"'{vip['subnet']}' is used by two virtual IPs")
        elif vip["subnet"] in static:
            yield vip.issue("subnet", f"'{vip['subnet']}' is already an interface address")
        yield from _virtual_ip_network(vip)
        if _NO_LAYER_2.fullmatch(device) and (mode != "ipalias" or vip["vhid"]):
            yield vip.issue("mode", f"CARP and Proxy ARP do not work on device '{device}'")
        if mode == "carp":
            if not vip["password"]:
                yield vip.issue("password", "is required, both nodes need the same one")
            if not vip["vhid"]:
                yield vip.issue("vhid", "is required")
            elif vhids[vhid] > 1:
                message = f"{vip['vhid']} is already used on interface '{vip['interface']}'"
                yield vip.issue("vhid", f"{message}; more addresses of a vhid are ipalias entries")
            other = "peer6" if family(vip["subnet"]) == "inet" else "peer"
            if vip[other]:
                yield vip.issue(other, "does not match the address family")
        elif mode == "ipalias" and vip["vhid"] and vhid not in vhids:
            message = f"there is no carp entry with vhid {vip['vhid']} on '{vip['interface']}'"
            yield vip.issue("vhid", message)


def _virtual_ip_network(vip: Item) -> Iterator[Issue]:
    address, bits = parse_address(vip["subnet"]), vip["subnet_bits"]
    assert address is not None  # already validated by fields.py
    if not bits:
        yield vip.issue("subnet", "needs a prefix length, for example 192.0.2.1/24")
        return
    network = parse_network(f"{address}/{bits}")
    if network is None:
        yield vip.issue("subnet_bits", f"/{bits} is not possible for '{address}'")
    elif vip["mode"] == "proxyarp":
        if network.network_address != address:
            yield vip.issue("subnet", f"has to be the network address {network}")
    elif isinstance(network, ipaddress.IPv4Network) and network.prefixlen <= 30:
        ends = (network.network_address, network.broadcast_address)
        if address in ends:
            yield vip.issue("subnet", f"'{address}' is no host address of {network}")
