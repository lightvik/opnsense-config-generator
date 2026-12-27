"""Warnings: OPNsense accepts these settings, but they will not do what they look like."""

import base64
import re
from collections.abc import Iterator

from ..document import Document, Item
from ..errors import Issue
from ..layout import PLUGINS
from ..reference import wireless_countries
from ..values import parse_address, parse_network
from . import plugin_advice
from .wireless import COMMON

# DER encoded object identifiers of certificate extensions, enough to tell whether they are present
_KEY_USAGE = bytes.fromhex("0603551d0f")
_PURPOSES = {
    "server": bytes.fromhex("06082b06010505070301"),
    "client": bytes.fromhex("06082b06010505070302"),
}
_REMOTE_LISTS = "forward.acl.remoteACLs.blacklists.blacklist"
_PEM_BLOCK = re.compile(rb"-----BEGIN [^-]*CERTIFICATE-----(.+?)-----END", re.DOTALL)


def check(document: Document) -> Iterator[Issue]:
    yield from _plugins(document)
    yield from _logins(document)
    yield from _high_availability(document)
    yield from _blocklists(document)
    yield from _own_name(document)
    yield from _dhcp_names(document)
    yield from _openvpn(document)
    yield from _wireless(document)
    if document["Dnscryptproxy/General"].on("enabled"):
        message = (
            "the first start needs internet access; without it the service stops and has to be "
            "started manually"
        )
        yield Issue(("dnscrypt_proxy",), message)
    for record in document.items("Bind/Record", "records.record"):
        if not record.on("enabled"):
            yield record.issue("enabled", "os-bind ignores this field and serves the record")
    if document["Legacy/Ntpd"].lists.get("servers") and document["Chrony/General"].on("enabled"):
        yield Issue(("chrony", "enabled"), "ntpd is enabled as well, remove 'ntpd.servers'")
    yield from plugin_advice.check(document)


def _own_name(document: Document) -> Iterator[Issue]:
    unbound, domain = document["Unbound/Unbound"], document["Legacy/System"]["domain"].lower()
    if not unbound.on("general.enabled") or unbound.on("general.noregrecords"):
        return
    for entry in unbound.items("dots.dot"):
        if entry.on("enabled") and entry["domain"].lower() == domain:
            message = (
                "Unbound answers for the name of the firewall itself, with the addresses of all "
                "interfaces; set 'noregrecords: true' to leave that to the forwarded zone"
            )
            yield entry.issue("domain", message)


def _dhcp_names(document: Document) -> Iterator[Issue]:
    unbound = document["Unbound/Unbound"]
    if "isc_dhcp" in document.sections:
        return
    if unbound.on("general.enabled") and unbound.on("general.regdhcp"):
        message = (
            "only reads the leases of the ISC DHCP plugin; forward the domain to Dnsmasq or use "
            "'regdhcpstatic' for reservations"
        )
        yield unbound.issue("general.regdhcp", message)


def _openvpn(document: Document) -> Iterator[Issue]:
    certificates = {
        cert["refid"]: _der(cert["crt"]) for cert in document.items("Trust/Cert", "cert")
    }
    for instance in document.items("OpenVPN/OpenVPN", "Instances.Instance"):
        role, certificate = instance["role"], certificates.get(instance["cert"])
        if not instance.on("enabled"):
            continue
        if certificate and not (_KEY_USAGE in certificate and _PURPOSES[role] in certificate):
            message = (
                f"the certificate needs a key usage and the extended key usage '{role}Auth', "
                f"peers with 'remote-cert-tls {role}' reject it"
            )
            yield instance.issue("cert", message)
        if role == "server" and instance["dev_type"] != "tap" and not instance["redirect_gateway"]:
            yield from _unreachable_dns(instance)


def _unreachable_dns(instance: Item) -> Iterator[Issue]:
    routes = [*instance.parts("push_route"), instance["server"], instance["server_ipv6"]]
    networks = [network for route in routes if (network := parse_network(route))]
    for server in instance.parts("dns_servers"):
        address = parse_address(server)
        if address is None or address.is_global or server in routes:
            continue
        if not any(address in network for network in networks):
            yield instance.issue("dns_servers", f"clients get no route to {server}, see push_route")


def _wireless(document: Document) -> Iterator[Issue]:
    """interfaces_wlan_configure() in interfaces.inc and Wlan::getConfig()."""
    interfaces = document.items("Legacy/Interfaces", "interface")
    started = {interface["if"] for interface in interfaces if interface.on("enable")}
    for clone in document.items("Interfaces/Wlan", "clone"):
        if clone["cloneif"] not in started:
            message = f"no enabled interface uses '{clone['cloneif']}', it will not be started"
            yield clone.issue("cloneif", message)
        if not clone.on("use_common"):
            for field in COMMON:
                if clone.values.get(field):
                    message = f"ignored, the entry of '{clone['if']}' with use_common decides"
                    yield clone.issue(field, message)
        elif clone["regdomain"] and clone["regcountry"]:
            domain = wireless_countries()[clone["regcountry"]]
            if domain != clone["regdomain"]:
                message = f"ignored, regcountry '{clone['regcountry']}' selects '{domain}'"
                yield clone.issue("regdomain", message)
        for field in ("rsn_preauth", "auth_server_port2", "auth_server_shared_secret2"):
            if clone.filled(field):
                yield clone.issue(field, "OPNsense stores this field but never uses it")
        if clone.on("wpa.enable") and clone["wpa.wpa_mode"] == "1":
            message = "1 is the outdated first version of WPA, use 2 for WPA2"
            yield clone.issue("wpa.wpa_mode", message)


def _der(encoded: str) -> bytes:
    """First certificate of a PEM file that is stored the way config.xml keeps it."""
    block = _PEM_BLOCK.search(base64.b64decode(encoded))
    return base64.b64decode(block[1]) if block else b""


def _blocklists(document: Document) -> Iterator[Issue]:
    """Saving the page in the web interface downloads the lists, an imported config.xml does not."""
    jobs = {job["command"] for job in document.items("Cron/Cron", "jobs.job") if job.on("enabled")}
    unbound = document.items("Unbound/Unbound", "dnsbl.blocklist")
    for section, command, active in (
        ("unbound", "unbound dnsbl", any(entry.on("enabled") for entry in unbound)),
        ("bind", "bind dnsblcron", _uses_lists(document["Bind/Dnsbl"])),
        ("dnscrypt_proxy", "dnscryptproxy dnsblcron", _uses_lists(document["Dnscryptproxy/Dnsbl"])),
    ):
        if active and command not in jobs:
            message = f"the lists are never downloaded without a cron entry for '{command}'"
            yield Issue((section, "dnsbl"), message)
    remote = [
        entry for entry in document.items("Proxy/Proxy", _REMOTE_LISTS) if entry.on("enabled")
    ]
    if remote and "proxy fetchacls" not in jobs:
        message = "the lists are never downloaded without a cron entry for 'proxy fetchacls'"
        yield Issue(remote[0].location[:-1], message)


def _uses_lists(settings: Item) -> bool:
    return settings.on("enabled") and settings["type"] != ""


def _plugins(document: Document) -> Iterator[Issue]:
    installed = document["Core/Firmware"].parts("plugins")
    for section, packages in PLUGINS.items():
        if section in document.sections and not set(packages) & set(installed):
            choice = " or ".join(packages)
            yield Issue((section,), f"has no effect without {choice} in system.firmware.plugins")


def _logins(document: Document) -> Iterator[Issue]:
    """local_user_set() in auth.inc and the AllowGroups line of openssh.inc."""
    system = document["Legacy/System"]
    if not system.on("ssh.enabled"):
        return
    admins: set[str] = set()
    for group in document.items("Auth/Group", "group"):
        if "page-all" in group.parts("priv"):
            admins.update(group.parts("member"))
    for user in document.items("Auth/User", "user"):
        if not user["authorizedkeys"] or user.on("disabled"):
            continue
        if user["uid"] == "0":
            if not system.on("ssh.permitrootlogin"):
                message = "ignored for root while system.ssh.permitrootlogin is off"
                yield user.issue("authorizedkeys", message)
        elif user["uid"] not in admins and "page-all" not in user.parts("priv"):
            message = "ignored, SSH requires membership in a group with the privilege 'page-all'"
            yield user.issue("authorizedkeys", message)
        elif not user["shell"]:
            yield user.issue("authorizedkeys", "ignored without a 'shell' like /bin/sh")


def _high_availability(document: Document) -> Iterator[Issue]:
    sync = document["Core/Hasync"]
    interface, peer = sync["pfsyncinterface"], sync["synchronizetoip"]
    if interface and not _pfsync_allowed(document, interface):
        message = f"no filter rule passes protocol PFSYNC on '{interface}'"
        yield sync.issue("pfsyncinterface", message)
    items = sync.parts("syncitems")
    if items and not peer:
        yield sync.issue("syncitems", "nothing is synchronised without synchronizetoip")
    if peer and not items:
        yield sync.issue("synchronizetoip", "nothing is synchronised without syncitems")
    if peer and not (sync["username"] and sync["password"]):
        yield sync.issue("password", "the other node rejects the synchronisation without a login")
    if "bind" in items and any(
        zone["type"] == "primary" for zone in document.items("Bind/Domain", "domains.domain")
    ):
        message = "'bind' replaces the zones of the other node, secondary zones become primary"
        yield sync.issue("syncitems", message)
    address = parse_address(peer)
    allowed = document["Legacy/System"].parts("webgui.interfaces")
    if address is None or not allowed:
        return
    for entry in document.items("Legacy/Interfaces", "interface"):
        network = parse_network(f"{entry['ipaddr']}/{entry['subnet']}")
        if network and address in network and entry.key not in allowed:
            message = f"the web interface of the peer has to listen on '{entry.key}' for the sync"
            yield document["Legacy/System"].issue("webgui.interfaces", message)


def _pfsync_allowed(document: Document, interface: str) -> bool:
    def matches(rule: Item) -> bool:
        interfaces = rule.parts("interface")
        return (
            rule.on("enabled")
            and rule["action"] == "pass"
            and rule["protocol"].upper() in ("PFSYNC", "ANY")
            and (not interfaces or interface in interfaces)
        )

    return any(matches(rule) for rule in document.items("Firewall/Filter", "rules.rule"))
