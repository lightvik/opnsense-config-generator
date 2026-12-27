"""OpenVPN, IPsec and WireGuard."""

from collections import Counter
from collections.abc import Iterator

from ..document import Document, Item
from ..errors import Issue
from ..values import family, parse_address, parse_network


def check(document: Document) -> Iterator[Issue]:
    authorities = {cert["refid"]: cert["caref"] for cert in document.items("Trust/Cert", "cert")}
    for instance in document.items("OpenVPN/OpenVPN", "Instances.Instance"):
        yield from _client(instance) if instance["role"] == "client" else _server(instance)
        yield from _openvpn_common(instance, authorities)
    yield from _ipsec(document)
    yield from _wireguard(document)


def _client(instance: Item) -> Iterator[Issue]:
    if not instance["remote"]:
        yield instance.issue("remote", "is required for a client")
    if bool(instance["username"]) != bool(instance["password"]):
        yield instance.issue("username", "username and password belong together")
    if not instance["cert"] and not instance["ca"]:
        yield instance.issue("cert", "a client needs a certificate or at least a ca")


def _server(instance: Item) -> Iterator[Issue]:
    if instance["dev_type"] == "tap":
        yield from _bridge(instance)
    else:
        if not instance["server"] and not instance["server_ipv6"]:
            yield instance.issue("server", "a tunnel network is required, IPv4 or IPv6")
        network = parse_network(instance["server"])
        point_to_point = instance["dev_type"] == "tun" and instance["topology"] == "p2p"
        if network and network.prefixlen > 29 and not point_to_point:
            yield instance.issue("server", "has to be /29 or larger unless the topology is p2p")
    if not instance["cert"]:
        yield instance.issue("cert", "is required for a server")
    if instance["verify_client_cert"] == "none" and not instance["authmode"]:
        message = "requires an authmode, otherwise clients would not be authenticated at all"
        yield instance.issue("verify_client_cert", message)
    if instance.on("username_as_common_name") and not instance["authmode"]:
        yield instance.issue("authmode", "is required for username_as_common_name")
    lifetime = instance["auth-gen-token"]
    if instance["reneg-sec"] == "0" and lifetime:
        message = "a token lifetime requires a renegotiation time"
        if lifetime == "0":
            message = "without renegotiation a token lifetime is required"
        yield instance.issue("auth-gen-token", message)
    for field in ("auth-gen-token-renewal", "auth-gen-token-secret"):
        if instance.filled(field) and not lifetime:
            yield instance.issue(field, "requires a token lifetime (auth_gen_token)")
    if instance["port-share"] and "tcp" not in instance["proto"]:
        yield instance.issue("port-share", "is only possible with TCP")


def _bridge(instance: Item) -> Iterator[Issue]:
    gateway, pool = parse_network(instance["bridge_gateway"]), instance["bridge_pool"]
    if bool(instance["bridge_gateway"]) != bool(pool):
        yield instance.issue("bridge_gateway", "bridge_gateway and bridge_pool belong together")
    elif pool and not gateway:
        yield instance.issue("bridge_gateway", "needs a prefix length, for example 192.0.2.1/24")
    elif gateway and pool:
        ends = [parse_address(end.strip()) for end in pool.split("-")]
        if len(ends) != 2 or not all(end is not None and end in gateway for end in ends):
            message = f"has to be a range 'first-last' inside of {gateway}"
            yield instance.issue("bridge_pool", message)


def _openvpn_common(instance: Item, authorities: dict[str, str]) -> Iterator[Issue]:
    if instance["cert"] and not instance["ca"] and not authorities.get(instance["cert"]):
        yield instance.issue("cert", "the certificate has no caref, set it there or set 'ca'")
    interval, timeout = instance["keepalive_interval"], instance["keepalive_timeout"]
    if instance.filled("keepalive_interval") != instance.filled("keepalive_timeout"):
        message = "keepalive_interval and keepalive_timeout belong together"
        yield instance.issue("keepalive_timeout", message)
    elif interval and timeout and int(timeout) < 2 * int(interval):
        yield instance.issue("keepalive_timeout", "has to be at least twice the interval")
    fast_io = "fast-io" in instance.parts("various_flags")
    if instance["dev_type"] == "ovpn":
        if "udp" not in instance["proto"]:
            yield instance.issue("proto", "dev_type 'ovpn' (DCO) only supports UDP")
        if instance.filled("fragment"):
            yield instance.issue("fragment", "is not possible with dev_type 'ovpn' (DCO)")
        if fast_io:
            message = "'fast-io' is not possible with dev_type 'ovpn' (DCO)"
            yield instance.issue("various_flags", message)
    elif fast_io and not instance["proto"].startswith("udp"):
        yield instance.issue("various_flags", "'fast-io' is only possible with UDP")


def _ipsec(document: Document) -> Iterator[Issue]:
    connections = document.items("IPsec/Swanctl", "Connections.Connection")
    ikev2 = {connection.key for connection in connections if connection["version"] == "2"}
    for connection in connections:
        if "mlkem" in connection["proposals"] and connection.key not in ikev2:
            yield connection.issue("proposals", "mlkem requires IKEv2 (version 2)")
    for child in document.items("IPsec/Swanctl", "children.child"):
        if "mlkem" in child["esp_proposals"] and child["connection"] not in ikev2:
            yield child.issue("esp_proposals", "mlkem requires IKEv2 (version 2)")
    for tunnel in document.items("IPsec/Swanctl", "VTIs.VTI"):
        for local, remote in (
            ("local", "remote"),
            ("tunnel_local", "tunnel_remote"),
            ("tunnel_local2", "tunnel_remote2"),
        ):
            if family(tunnel[local]) != family(tunnel[remote]):
                message = f"needs the same address family as {tunnel.label(remote)}"
                yield tunnel.issue(local, message)
    for policy in document.items("IPsec/Swanctl", "SPDs.SPD"):
        if bool(policy["reqid"]) == bool(policy["connection_child"]):
            yield policy.issue("reqid", "set either reqid or connection_child")
    for peer in document.items("IPsec/Swanctl", "remotes.remote"):
        if peer["cacerts"] and peer["certs"]:
            yield peer.issue("cacerts", "excludes certs")


def _wireguard(document: Document) -> Iterator[Issue]:
    servers = [s for s in document.items("Wireguard/Server", "servers.server") if s.on("enabled")]
    ports = Counter(server["port"] for server in servers if server["port"])
    for server in servers:
        if ports[server["port"]] > 1:
            yield server.issue("port", f"port {server['port']} is used by two instances")
