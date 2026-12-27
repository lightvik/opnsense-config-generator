"""Plugins whose services do not start or do not work with incomplete settings.

The web interface accepts most of these gaps, the generated file of the service then lacks a line.
"""

from collections.abc import Iterator

from ..document import Document, Item
from ..errors import Issue
from ..reference import option_list
from ..values import is_hostname, is_url
from .tools import require, require_for, require_given

# model, switch, fields that are needed when it is on
_NEEDED = (
    ("Telegraf/Output", "influx_enable", ("influx_url", "influx_database")),
    (
        "Telegraf/Output",
        "influx_v2_enable",
        ("influx_v2_url", "influx_v2_token", "influx_v2_organization", "influx_v2_bucket"),
    ),
    ("Telegraf/Output", "graphite_enable", ("graphite_server",)),
    ("Telegraf/Output", "graylog_enable", ("graylog_server",)),
    ("Telegraf/Output", "elastic_enable", ("elastic_url",)),
    ("Telegraf/Output", "datadog_enable", ("datadog_apikey",)),
    ("Telegraf/Output", "mqtt_enable", ("mqtt_servers",)),
    ("Telegraf/Output", "opentelemetry_enable", ("opentelemetry_server",)),
    ("Telegraf/Input", "ping", ("ping_hosts",)),
    ("Telegraf/Input", "ping6", ("ping6_hosts",)),
    ("Zabbixproxy/General", "enabled", ("server",)),
    ("Zabbixproxy/General", "encryption", ("encryptionidentity", "encryptionpsk")),
    (
        "Postfix/General",
        "smtpauth_enabled",
        ("relayhost", "smtpauth_user", "smtpauth_password"),
    ),
    ("Freeradius/Eap", "enable_client_cert", ("ca", "certificate")),
    ("Cloudflared/Cloudflared", "general.enabled", ("general.token",)),
    ("Ntopng/General", "enabled", ("interface",)),
)
_HOME_SERVERS = {
    "ipv4": ("ipaddr",),
    "ipv6": ("ipaddr6",),
    "virtual_server": ("virtualserver",),
}
_NUT_DRIVERS = (
    "usbhid",
    "apcsmart",
    "apcupsd",
    "bcmxcpusb",
    "blazerusb",
    "blazerser",
    "qx",
    "riello",
    "snmp",
)


def check(document: Document) -> Iterator[Issue]:
    for model, switch, fields in _NEEDED:
        item = document[model]
        if item.on(switch):
            yield from require(item, f"for {item.label(switch)}", *fields)
    yield from _freeradius(document)
    yield from _dynamic_dns(document["DynDNS/DynDNS"])
    yield from _ups(document["Nut/Nut"])
    yield from _rspamd(document["Rspamd/RSpamd"])
    yield from _upnp(document)
    yield from _igmp_proxy(document)
    repeater = document["MDNSRepeater/MDNSRepeater"]
    if repeater.on("enabled") and not 2 <= len(repeater.parts("interfaces")) <= 5:
        yield repeater.issue("interfaces", "needs two to five interfaces")
    tor = document["Tor/General"]
    if tor.on("enabled") and tor["control_port"] and not tor["control_port_password"]:
        message = "is required for control_port; set 'control_port: \"\"' to do without it"
        yield tor.issue("control_port_password", message)
    if document["Maltrail/Server"].on("enabled"):
        yield from require_given(document["Maltrail/General"], "for the server", "adminpassword")


def _freeradius(document: Document) -> Iterator[Issue]:
    general, eap = document["Freeradius/General"], document["Freeradius/Eap"]
    if general.on("ldap_enabled"):
        yield from require(document["Freeradius/Ldap"], "for ldap_enabled", "server")
    if general.on("mysql"):
        yield from require_given(general, "for mysql", "mysqlpassword")
    if float(eap["tls_min_version"]) > float(eap["tls_max_version"]):
        yield eap.issue("tls_max_version", "is lower than tls_min_version")
    proxy = document["Freeradius/Proxy"]
    servers = proxy.items("homeservers.homeserver")
    pools = proxy.items("homeserverpools.homeserverpool")
    realms = proxy.items("realms.realm")
    for server in servers:
        yield from require_given(server, "for a home server", "secret")
        yield from require_for(server, "addresstype", _HOME_SERVERS)
        if server["type"] == "authacct":
            message = "FreeRADIUS does not know what the plugin writes, use one server per type"
            yield server.issue("type", message)
    names = {server["name"] for server in servers if server.on("enabled")}
    for pool in pools:
        for name in (*pool.parts("homeservers"), pool["fallback"]):
            if name and name not in names:
                field = "fallback" if name == pool["fallback"] else "homeservers"
                yield pool.issue(field, f"there is no enabled home server '{name}'")
    names = {pool["name"] for pool in pools if pool.on("enabled")}
    for realm in realms:
        for field in ("auth_pool", "acct_pool"):
            if realm[field] and realm[field] not in names:
                message = f"there is no enabled home server pool '{realm[field]}'"
                yield realm.issue(field, message)


def _dynamic_dns(settings: Item) -> Iterator[Issue]:
    backend = settings["general.backend"]
    for account in settings.items("accounts.account"):
        service, server = account["service"], account["server"]
        theirs = account.field_spec("service").options  # those of ddclient
        if service not in (option_list("dyndns_services") if backend == "opnsense" else theirs):
            yield account.issue("service", f"backend '{backend}' does not support '{service}'")
        if backend != "opnsense" and account["checkip"] in ("if", "if6"):
            message = f"'{account['checkip']}' needs backend 'opnsense'"
            yield account.issue("checkip", message)
        if service == "powerdns" or (
            service == "custom" and account["protocol"] in ("get", "post", "put")
        ):
            if not is_url(server):
                yield account.issue("server", f"needs the URL of the server, got '{server}'")
        elif service == "custom" and not is_hostname(server):
            yield account.issue("server", f"needs the host name of the server, got '{server}'")


def _ups(nut: Item) -> Iterator[Issue]:
    if not nut.on("general.enable"):
        return
    if nut["general.mode"] == "netclient":
        yield from require(nut, "for mode 'netclient'", "netclient.address")
        yield from require(nut, "for mode 'netclient'", "netclient.user", "netclient.password")
        if not nut.on("netclient.enable"):
            yield nut.issue("netclient.enable", "has to be on for mode 'netclient'")
        return
    yield from require_given(nut, "for NUT", "account.admin_password", "account.mon_password")
    drivers = [name for name in _NUT_DRIVERS if nut.on(f"{name}.enable")]
    if len(drivers) != 1:
        found = f", not {' and '.join(drivers)}" if drivers else ""
        yield nut.issue("general.mode", f"needs exactly one enabled driver{found}")


def _rspamd(rspamd: Item) -> Iterator[Issue]:
    if rspamd["general.subjectscore"]:  # the template writes both actions or none
        yield from require(rspamd, "for subjectscore", "general.headerscore")
    limits = rspamd.spec.children["rate_limit"].children  # type: ignore[union-attr]
    for name in limits:
        path = f"rate_limit.{name}"
        if f"{path}.count" in rspamd.keys and bool(rspamd[f"{path}.count"]) != bool(
            rspamd[f"{path}.time"]
        ):
            missing = "time" if rspamd[f"{path}.count"] else "count"
            yield rspamd.issue(f"{path}.{missing}", "a limit needs count and time")


def _upnp(document: Document) -> Iterator[Issue]:
    """services_upnp.php"""
    upnp = document["Legacy/Miniupnpd"]
    inside = upnp.parts("iface_array")
    if upnp.on("enable") and not (upnp.on("enable_upnp") or upnp.on("enable_natpmp")):
        yield upnp.issue("enable_upnp", "needs enable_upnp or enable_natpmp")
    for name in inside:
        if name in ("wan", upnp["ext_iface"]):
            yield upnp.issue("iface_array", f"'{name}' is no internal interface")
    if upnp["overridewanip"] and upnp["stun_host"]:
        yield upnp.issue("overridewanip", "cannot be combined with stun_host")
    if upnp["overridesubnet"] and len(inside) > 1:
        yield upnp.issue("overridesubnet", "needs a single internal interface")
    for field, other in (("download", "upload"), ("upload", "download")):
        if upnp[other]:
            yield from require(upnp, f"with {other}", field)


def _igmp_proxy(document: Document) -> Iterator[Issue]:
    """'igmpproxy' refuses to start without exactly one upstream interface."""
    entries = document.items("Legacy/IgmpProxy", "igmpentry")
    upstream = [entry for entry in entries if entry["type"] == "upstream"]
    if entries and not upstream:
        yield entries[0].issue("type", "one of the entries has to be of type 'upstream'")
    for entry in upstream[1:]:
        yield entry.issue("type", "there is already an entry of type 'upstream'")
