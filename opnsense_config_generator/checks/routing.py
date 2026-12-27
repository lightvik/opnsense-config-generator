"""Gateways, gateway groups and static routes."""

from collections.abc import Iterator

from ..document import Document, Item
from ..errors import Issue
from ..references import Names
from ..values import family

# GatewayField::getDpingerDefaults()
_DPINGER = {
    "latencylow": 200,
    "latencyhigh": 500,
    "losslow": 10,
    "losshigh": 20,
    "interval": 1,
    "loss_interval": 4,
    "time_period": 60,
}


def check(document: Document) -> Iterator[Issue]:
    names = Names(document)
    gateways = document.items("Routing/Gateways", "gateway_item")
    for gateway in gateways:
        yield from _gateway(gateway, names)
        yield from _monitor(gateway, gateways)
    for group in document.items("Routing/GatewayGroups", "gateway_group"):
        if group["name"] in names.gateways:
            yield group.issue("name", f"there is already a gateway called '{group['name']}'")
        members = [name for tier in _TIERS for name in group.parts(tier)]
        if not members:
            yield group.issue("item", "at least one tier needs a gateway")
        for name in members:
            if members.count(name) > 1:
                yield group.issue("item", f"gateway '{name}' is used in several tiers")
                break
    for route in document.items("Routes/Route", "route"):
        ours = family(route["network"])
        theirs = names.gateways.get(route["gateway"], ("", ""))[1]
        # an IPv6 next hop may carry IPv4 traffic, RFC 5549
        if theirs == "inet" and ours == "inet6":
            yield route.issue("gateway", f"'{route['gateway']}' is an IPv4 gateway")


_TIERS = ("item", "item2", "item3", "item4", "item5")


def _gateway(gateway: Item, names: Names) -> Iterator[Issue]:
    protocol = gateway["ipprotocol"]
    for field in ("gateway", "monitor"):
        found = family(gateway[field])
        if gateway[field] not in ("", "dynamic") and found != protocol:
            yield gateway.issue(field, f"'{gateway[field]}' is no {protocol} address")
    if gateway["gateway"] in ("", "dynamic"):
        interface = names.interfaces[gateway["interface"]]
        if family(interface["ipaddr" if protocol == "inet" else "ipaddrv6"]):
            message = f"interface '{gateway['interface']}' has a static address"
            yield gateway.issue("gateway", f"is required, {message}")

    def threshold(field: str) -> int:
        return int(gateway[field]) if gateway.filled(field) else _DPINGER[field]

    if threshold("latencylow") > threshold("latencyhigh"):
        yield gateway.issue("latencyhigh", "has to be higher than latencylow")
    if threshold("losslow") > threshold("losshigh"):
        yield gateway.issue("losshigh", "has to be higher than losslow")
    if threshold("time_period") < 2 * (threshold("interval") + threshold("loss_interval")):
        yield gateway.issue("time_period", "has to be at least 2 * (interval + loss_interval)")


def _monitor(gateway: Item, gateways: list[Item]) -> Iterator[Issue]:
    """Two monitors of the same address need a host route each, which cannot work."""
    for other in gateways:
        if other is gateway or not gateway["monitor"] or other["monitor"] != gateway["monitor"]:
            continue
        if not (gateway.on("monitor_noroute") and other.on("monitor_noroute")):
            message = f"'{gateway['monitor']}' already monitors gateway '{other['name']}'"
            yield gateway.issue("monitor", message)
            break
