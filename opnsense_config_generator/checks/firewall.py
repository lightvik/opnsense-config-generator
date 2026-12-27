"""Aliases, filter and NAT rules, traffic shaper."""

import re
from collections.abc import Iterator

from ..document import Document, Item
from ..errors import Issue
from ..values import Network, family, parse_network

_PORT_PROTOCOLS = ("TCP", "UDP", "TCP/UDP")
_TCP_ONLY = (
    "statetimeout",
    "max-src-conn",
    "max-src-conn-rate",
    "max-src-conn-rates",
    "overload",
    "tcpflags1",
    "tcpflags2",
    "tcpflags_any",
)
_STATEFUL_ONLY = (
    "statetimeout",
    "max",
    "max-src-states",
    "max-src-nodes",
    "max-src-conn",
    "adaptivestart",
    "adaptiveend",
)


def check(document: Document) -> Iterator[Issue]:
    for alias in document.items("Firewall/Alias", "aliases.alias"):
        yield from _alias(alias)
    for rule in document.items("Firewall/Filter", "rules.rule"):
        yield from _common(rule)
        yield from _filter_rule(document, rule)
    source_nat = document.items("Firewall/Filter", "snatrules.rule")
    for rule in source_nat:
        yield from _common(rule)
        yield from _source_nat(document, rule)
    mode = document["Legacy/OutboundNat"]["mode"]
    if source_nat and mode in ("automatic", "disabled"):
        message = f"the mode '{mode}' ignores nat.outbound_rules, use hybrid or advanced"
        yield document["Legacy/OutboundNat"].issue("mode", message)
    for rule in document.items("Firewall/Filter", "npt.rule"):
        yield from _prefix_translation(document, rule)
    for rule in document.items("Firewall/Filter", "onetoone.rule"):
        yield from _one_to_one(rule)
    for rule in document.items("Firewall/DNat", "rule"):
        yield from _port_forward(rule)
    for pipe in document.items("TrafficShaper/TrafficShaper", "pipes.pipe"):
        factor = {"Kbit": 10**3, "Mbit": 10**6, "Gbit": 10**9}.get(pipe["bandwidthMetric"], 1)
        if int(pipe["bandwidth"]) * factor > 2**32 - 1:
            yield pipe.issue("bandwidth", "exceeds the maximum of 4294967295 bit/s")


def _alias(alias: Item) -> Iterator[Issue]:
    if alias["type"] == "port" and not alias["content"]:
        yield alias.issue("content", "is required for this type")
    username, password = alias["username"], alias["password"]
    match alias["authtype"]:
        case "Basic" | "Header" if not (username and password):
            yield alias.issue("authtype", "requires username and password")
        case "Bearer" | "Header" as method:
            if not re.fullmatch(r"[A-Za-z0-9_.-]{1,512}", password):
                yield alias.issue("password", f"not usable for authtype {method}")
            if method == "Header" and not re.fullmatch(r"[A-Za-z0-9_.-]{1,255}", username):
                yield alias.issue("username", "not usable as a header name")


def _wrong_family(rule: Item, *fields: str) -> Iterator[Issue]:
    wanted = rule["ipprotocol"]
    for field in fields:
        for part in rule.parts(field):
            found = family(part)
            if found and wanted and found != wanted:
                message = f"'{part}' does not match ipprotocol '{wanted}'"
                if wanted == "inet46":
                    message += ", use one rule per address family"
                yield rule.issue(field, message)


def _common(rule: Item) -> Iterator[Issue]:
    """What filter and source NAT rules share."""
    protocol = rule["protocol"]
    for field in ("source_port", "destination_port"):
        if rule[field] and protocol not in _PORT_PROTOCOLS:
            yield rule.issue(field, "ports require protocol TCP, UDP or TCP/UDP")
    yield from _wrong_family(rule, "source_net", "destination_net")
    for side in ("source", "destination"):
        networks = rule.parts(f"{side}_net")
        if len(networks) > 1:
            if "any" in networks:
                yield rule.issue(f"{side}_net", "'any' cannot be combined with other entries")
            if rule.on(f"{side}_not"):
                yield rule.issue(f"{side}_not", "only a single network can be inverted")


def _filter_rule(document: Document, rule: Item) -> Iterator[Issue]:
    protocol = rule["protocol"]
    if rule["icmptype"] and protocol != "ICMP":
        yield rule.issue("icmptype", "requires protocol ICMP")
    if rule["icmp6type"] and protocol != "IPV6-ICMP":
        yield rule.issue("icmp6type", "requires protocol IPV6-ICMP")
    if protocol not in ("TCP", "TCP/UDP"):
        for field in _TCP_ONLY:
            if rule.filled(field):
                yield rule.issue(field, "requires protocol TCP or TCP/UDP")
    if rule.on("interfacenot") and len(rule.parts("interface")) != 1:
        yield rule.issue("interfacenot", "requires exactly one interface")
    if rule["received-on"] and rule["direction"] != "out":
        yield rule.issue("received-on", "requires direction 'out'")
    if rule.on("received-on-not") and len(rule.parts("received-on")) != 1:
        yield rule.issue("received-on-not", "requires exactly one received_on interface")
    yield from _adaptive_timeouts(rule)
    if rule["statetype"] == "none":
        for field in _STATEFUL_ONLY:
            if rule.filled(field):
                yield rule.issue(field, "has no effect without states (statetype none)")
    rate = ("max-src-conn-rate", "max-src-conn-rates")
    for field, other in (rate, rate[::-1]):
        if rule.filled(other) and not rule.filled(field):
            yield rule.issue(field, f"has to be set together with {rule.label(other)}")
    if rule["tcpflags1"] and not rule["tcpflags2"]:
        yield rule.issue("tcpflags2", "has to name the flags that tcpflags1 is checked against")
    if rule["tcpflags1"] and rule["tcpflags2"] and rule.on("tcpflags_any"):
        yield rule.issue("tcpflags_any", "excludes tcpflags1 and tcpflags2")
    if rule["set-prio-low"] and not rule["set-prio"]:
        yield rule.issue("set-prio-low", "requires set_prio")
    yield from _shaper(document, rule)
    if rule["divert-to"] and rule["action"] != "pass":
        yield rule.issue("divert-to", "requires action 'pass'")
    for field in ("gateway", "replyto"):
        if rule[field] and rule["direction"] == "any":
            yield rule.issue(field, "requires direction 'in' or 'out'")
    if rule["gateway"] and rule["replyto"]:
        yield rule.issue("replyto", "cannot be combined with a gateway")


def _adaptive_timeouts(rule: Item) -> Iterator[Issue]:
    start, end, limit = rule["adaptivestart"], rule["adaptiveend"], rule["max"]
    if bool(start) != bool(end) or (start == "0") != (end == "0"):
        yield rule.issue("adaptivestart", "adaptivestart and adaptiveend belong together")
    elif start == "0" and not rule.filled("max"):
        yield rule.issue("max", "is required to disable adaptive timeouts")
    elif rule.filled("adaptiveend"):
        if limit and int(limit) > int(end):
            yield rule.issue("adaptiveend", "has to be greater than max")
        if int(start) > int(end):
            yield rule.issue("adaptiveend", "has to be greater than adaptivestart")


def _shaper(document: Document, rule: Item) -> Iterator[Issue]:
    if not rule["shaper2"]:
        return
    if not rule["shaper1"]:
        yield rule.issue("shaper2", "requires shaper1")
        return
    pipes = {pipe.key for pipe in document.items("TrafficShaper/TrafficShaper", "pipes.pipe")}
    if (rule["shaper1"] in pipes) != (rule["shaper2"] in pipes):
        yield rule.issue("shaper2", "a pipe and a queue cannot be combined")


def _source_nat(document: Document, rule: Item) -> Iterator[Issue]:
    if rule["target"] == "any":
        yield rule.issue("target", "cannot be 'any'")
    yield from _wrong_family(rule, "target")
    port = rule["target_port"]
    if port and rule["protocol"] not in _PORT_PROTOCOLS:
        yield rule.issue("target_port", "ports require protocol TCP, UDP or TCP/UDP")
    for alias in document.items("Firewall/Alias", "aliases.alias"):
        if alias["name"] == port and len(alias["content"].split("\n")) != 1:
            yield rule.issue("target_port", f"alias '{port}' has to contain exactly one entry")
    if rule.on("endpoint-independent") and rule["protocol"] != "UDP":
        yield rule.issue("endpoint-independent", "requires protocol UDP")
    if rule["poolopts_sourcehashkey"] and rule["poolopts"] != "source-hash":
        yield rule.issue("poolopts_sourcehashkey", "requires poolopts 'source-hash'")


def _prefix_translation(document: Document, rule: Item) -> Iterator[Issue]:
    internal, external = parse_network(rule["source_net"]), parse_network(rule["destination_net"])
    if internal and external and internal.prefixlen != external.prefixlen:
        yield rule.issue("destination_net", "needs the same prefix length as the source")
    tracked = rule["trackif"]
    if not tracked:
        return
    interfaces = {item.key: item for item in document.items("Legacy/Interfaces", "interface")}
    upstream = interfaces[rule["interface"]]
    if rule["destination_net"]:
        yield rule.issue("trackif", "cannot be combined with a destination")
    elif upstream["ipaddrv6"] != "dhcp6":
        yield rule.issue("trackif", f"interface '{rule['interface']}' does not use DHCPv6")
    elif tracked == rule["interface"]:
        if not upstream["dhcp6-prefix-id"]:
            yield rule.issue("trackif", f"interface '{tracked}' has no dhcp6_prefix_id")
    elif interfaces[tracked]["track6-interface"] != rule["interface"]:
        yield rule.issue("trackif", f"interface '{tracked}' does not track the rule interface")


def _one_to_one(rule: Item) -> Iterator[Issue]:
    fields = ("external", "source_net", "destination_net")
    networks = {name: parse_network(rule[name]) or _host(rule[name]) for name in fields}
    if len({network.version for network in networks.values() if network}) > 1:
        yield rule.issue("external", "source, destination and external mix address families")
    if rule["type"] == "binat" and rule.on("enabled"):
        source, external = networks["source_net"], networks["external"]
        if source is None:
            yield rule.issue("source_net", "type 'binat' requires an address or a network")
        elif external and external.prefixlen != source.prefixlen:
            yield rule.issue("external", "needs the same prefix length as the source")


def _host(address: str) -> Network | None:
    return parse_network(address + ("/32" if family(address) == "inet" else "/128"))


def _port_forward(rule: Item) -> Iterator[Issue]:
    protocol = rule["protocol"]
    for field in ("source.port", "destination.port", "local-port"):
        if rule[field] and protocol not in ("tcp", "udp", "tcp/udp"):
            yield rule.issue(field, "ports require protocol tcp, udp or tcp/udp")
    if rule["ipprotocol"] in ("inet", "inet6"):
        yield from _wrong_family(rule, "source.network", "destination.network", "target")
    if rule.on("nordr"):
        for field in ("target", "local-port"):
            if rule[field]:
                yield rule.issue(field, "has to be empty when 'nordr' is set")
    elif not rule["target"]:
        yield rule.issue("target", "is required")
