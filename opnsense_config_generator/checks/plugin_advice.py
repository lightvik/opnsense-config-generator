"""Warnings about plugins, see advice.py."""

from collections.abc import Iterator

from ..document import Document, Item
from ..errors import Issue
from ..layout import PLUGINS
from ..values import family

# model, switch -> model and switch of the service it relies on
_RELIES_ON = (
    ("Ntopng/General", "enabled", "Redis/Redis", "general.enabled"),
    ("Rspamd/RSpamd", "general.enable_redis_plugin", "Redis/Redis", "general.enabled"),
    ("Postfix/Antispam", "enable_rspamd", "Rspamd/RSpamd", "general.enabled"),
    ("CICAP/Antivirus", "enable_clamav", "ClamAV/General", "enabled"),
)


def check(document: Document) -> Iterator[Issue]:
    yield from _switches(document)
    for model, switch, needed, needed_switch in _RELIES_ON:
        item, service = document[model], document[needed]
        if item.on(switch) and not service.on(needed_switch):
            name = ".".join(str(part) for part in service.keys[needed_switch])
            yield item.issue(switch, f"does not work without '{name}: true'")
    yield from _web_ports(document)
    yield from _haproxy(document)
    yield from _nginx(document)
    yield from _frr(document)
    yield from _isc_dhcp(document)
    yield from _tor(document)
    caddy = document["Caddy/Caddy"]
    if caddy.items("reverseproxy.layer4") and not caddy.on("general.EnableLayer4"):
        yield caddy.issue("reverseproxy.layer4", "has no effect without enable_layer4")
    for server in document.items("Relayd/Relayd", "virtualserver"):
        if server["type"] == "redirect" and server["transport_type"] == "route":
            message = (
                "os-relayd writes the name of the interface instead of its device, which fails"
            )
            yield server.issue("transport_type", message)
    rspamd = document["Rspamd/RSpamd"]
    if rspamd["general.headerscore"] and not rspamd["general.subjectscore"]:
        yield rspamd.issue("general.headerscore", "ignored without subjectscore")
    clamav = document["ClamAV/General"]
    if clamav.on("enabled"):
        if clamav.on("fc_enabled"):
            message = (
                "ClamAV does not start before the first download of signatures, "
                "run 'configctl clamav start' or reboot after it"
            )
        else:
            message = "ClamAV does not start without signatures, see 'fc_enabled'"
        yield clamav.issue("enabled", message)
    yield from _joining(document)


def _switches(document: Document) -> Iterator[Issue]:
    """Settings of a plugin that nobody turned on; an explicit 'enabled: false' is fine."""
    for model in document.models.values():
        for path, location in model.keys.items():
            if len(location) != 2 or location[1] != "enabled" or location[0] not in PLUGINS:
                continue
            given = path in model.values or location[0] not in document.sections
            if not given and not model.on(path):
                yield Issue(location[:1], "has no effect without 'enabled: true'")


def _joining(document: Document) -> Iterator[Issue]:
    """What only happens when a button of the web interface is pressed."""
    for network in document.items("Zerotier/Zerotier", "networks.network"):
        if network.on("enabled"):
            command = f"configctl zerotier join {network['networkId']}"
            yield network.issue("networkId", f"run '{command}' once to join the network")
        elif "enabled" not in network.values:
            yield network.issue("enabled", "has no effect without 'enabled: true'")
    netbird = document["Netbird/Authentication"]
    if netbird["setupKey"]:
        message = "press 'Connect' in VPN: NetBird: Authentication once to use the key"
        yield netbird.issue("setupKey", message)


def _web_ports(document: Document) -> Iterator[Issue]:
    system = document["Legacy/System"]
    secure = system["webgui.protocol"] == "https"
    taken = {system["webgui.port"] or ("443" if secure else "80")}
    if secure and not system.on("webgui.disablehttpredirect"):
        taken.add("80")
    caddy = document["Caddy/Caddy"]
    if caddy.on("general.enabled"):
        for field, default in (("general.HttpPort", "80"), ("general.HttpsPort", "443")):
            if (caddy[field] or default) in taken:
                yield caddy.issue(field, _occupied(caddy[field] or default))
    if document["HAProxy/HAProxy"].on("general.enabled"):
        for frontend in document.items("HAProxy/HAProxy", "frontends.frontend"):
            for address in frontend.parts("bind") if frontend.on("enabled") else ():
                if address.rpartition(":")[2] in taken:
                    yield frontend.issue("bind", _occupied(address.rpartition(":")[2]))
    if document["Nginx/Nginx"].on("general.enabled"):
        for server in document.items("Nginx/Nginx", "http_server"):
            for field in ("listen_http_address", "listen_https_address"):
                for address in server.parts(field):
                    if address.rpartition(":")[2] in taken:
                        yield server.issue(field, _occupied(address.rpartition(":")[2]))


def _occupied(port: str) -> str:
    return (
        f"the web interface uses port {port}, move it with system.webgui.port and "
        "disablehttpredirect"
    )


def _haproxy(document: Document) -> Iterator[Issue]:
    haproxy = document["HAProxy/HAProxy"]
    for condition in haproxy.items("acls.acl"):
        if condition["expression"] == "path_dir":
            message = "os-haproxy loses the value of 'path_dir', use path_beg or path_sub"
            yield condition.issue("expression", message)
    for server in haproxy.items("servers.server"):
        if server["linkedResolver"] and server["type"] != "template":
            message = "only used for type 'template', set linked_resolver of the backend instead"
            yield server.issue("linkedResolver", message)
        if not server.on("enabled") or "none" in haproxy.parts("general.defaults.init_addr"):
            continue
        field = {"static": "address", "template": "serviceName"}.get(server["type"], "")
        if field and not family(server[field]):
            message = (
                f"HAProxy does not start while '{server[field]}' cannot be resolved, "
                "add 'none' to defaults.init_addr to avoid that"
            )
            yield server.issue(field, message)


def _nginx(document: Document) -> Iterator[Issue]:
    if not document["Nginx/Nginx"].on("general.enabled"):
        return
    for server in document.items("Nginx/Nginx", "upstream_server"):
        if not family(server["server"]):
            message = f"nginx does not start while '{server['server']}' cannot be resolved"
            yield server.issue("server", message)


def _frr(document: Document) -> Iterator[Issue]:
    for neighbor in document.items("Quagga/BGP", "neighbors.neighbor"):
        version = family(neighbor["address"])
        for field, wanted in (("updatesource", "inet"), ("linklocalinterface", "inet6")):
            if neighbor[field] and version != wanted:
                kind = "IPv4" if wanted == "inet" else "IPv6"
                yield neighbor.issue(field, f"ignored, it is only used for {kind} neighbors")
        for field, other in (("keepalive", "holddown"), ("holddown", "keepalive")):
            if neighbor[field] and not neighbor[other]:
                yield neighbor.issue(field, f"ignored without {other}")


def _isc_dhcp(document: Document) -> Iterator[Issue]:
    interfaces = {i.key: i for i in document.items("Legacy/Interfaces", "interface")}
    others = {
        name: "Kea"
        for name in document["Kea/KeaDhcpv4"].parts("general.interfaces")
        if document["Kea/KeaDhcpv4"].on("general.enabled")
    }
    if document["Dnsmasq/Dnsmasq"].on("enable"):
        for entry in document.items("Dnsmasq/Dnsmasq", "dhcp_ranges"):
            if family(entry["start_addr"]) == "inet":
                others[entry["interface"]] = "Dnsmasq"
    for server in document.items("Legacy/Dhcpd", "interface"):
        if server.on("enable") and server.key in others:
            message = f"{others[server.key]} serves '{server.key}' as well, use one of them"
            yield server.issue("enable", message)
        yield from _dynamic_updates(server)
    for server in document.items("Legacy/Dhcpdv6", "interface"):
        yield from _dynamic_updates(server)
        interface = interfaces.get(server.key)
        if interface is None or interface["ipaddrv6"] != "track6":
            continue
        if server.on("enable") and not interface.on("dhcpd6track6allowoverride"):
            message = "ignored for a tracked prefix without dhcpd6track6allowoverride"
            yield server.issue("enable", message)


def _dynamic_updates(server: Item) -> Iterator[Issue]:
    if server.on("ddnsupdate") and not (server["ddnsdomain"] and server["ddnsdomainprimary"]):
        yield server.issue("ddnsupdate", "needs ddnsdomain and ddnsdomainprimary")


def _tor(document: Document) -> Iterator[Issue]:
    general = document["Tor/General"]
    for entry in general.items("client_authentications.client_auth"):
        yield entry.issue("onion_service", "only version 2 services used this, Tor dropped them")
    reachable = {acl["hiddenservice"] for acl in document.items("Tor/HiddenServiceACL", _ACLS)}
    for service in document.items("Tor/HiddenService", "service"):
        if service["clients"]:
            yield service.issue("clients", "only version 2 services used this, Tor dropped them")
        if service.key not in reachable:
            yield service.issue("name", "has no port, add an entry to hidden_service_acls")


_ACLS = "hiddenserviceacl"
