"""Routing protocols of os-frr: STATICd.php, BFD.php and what FRR itself refuses to load."""

from collections.abc import Iterator

from ..document import Document, Item
from ..errors import Issue
from ..values import family
from .tools import require


def check(document: Document) -> Iterator[Issue]:
    for route in document.items("Quagga/STATICd", "routes.route"):
        if not (route["gateway"] or route["interfacename"]):
            yield route.issue("gateway", "needs a gateway or an interface")
        if route["gateway"] and family(route["gateway"]) != family(route["network"]):
            yield route.issue("gateway", f"does not fit the network {route['network']}")
    for peer in document.items("Quagga/BFD", "neighbors.neighbor"):
        if peer.on("multihop") and family(peer["address"]) == "inet6":
            yield peer.issue("multihop", "is only supported for IPv4")
    yield from _bgp(document)
    yield from _ospf(document["Quagga/OSPF"])


def _bgp(document: Document) -> Iterator[Issue]:
    bgp = document["Quagga/BGP"]
    for neighbor in bgp.items("neighbors.neighbor"):
        group = document.find("Quagga/BGP", "peergroups.peergroup", neighbor["peergroup"])
        if not any(
            peer["remoteas"] or peer["remote_as_mode"] for peer in (neighbor, group) if peer
        ):
            yield neighbor.issue("remoteas", "needs remoteas or remote_as_mode")
    for entry in bgp.items("prefixlists.prefixlist"):
        found = family(entry["network"].split()[0])
        if found and found != {"IPv4": "inet", "IPv6": "inet6"}[entry["version"]]:
            yield entry.issue("version", f"does not fit the network {entry['network']}")


def _ospf(ospf: Item) -> Iterator[Issue]:
    networks = [network for network in ospf.items("networks.network") if network.on("enabled")]
    for interface in ospf.items("interfaces.interface"):
        if interface["authtype"]:
            yield from require(interface, "for authtype", "authkey")
        if interface["area"] and interface.on("enabled") and networks:
            message = "cannot be combined with entries in 'networks', assign areas in one place"
            yield interface.issue("area", message)
