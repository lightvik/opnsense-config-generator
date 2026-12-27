"""HAProxy, Caddy, Nginx, Squid and Relayd."""

import re
from collections.abc import Iterator

from ..document import Document, Item
from ..errors import Issue
from .tools import require, require_for, require_given, unique


def check(document: Document) -> Iterator[Issue]:
    yield from _haproxy(document)
    yield from _caddy(document)
    yield from _nginx(document)
    yield from _squid(document)
    yield from _relayd(document)


# HAProxy: the template replaces incomplete entries with a comment that starts with '# ERROR'

_NO_VALUE = {
    "http_auth",
    "quic_enabled",
    "src_is_local",
    "ssl_c_verify",
    "ssl_fc",
    "stopping",
    "traffic_is_http",
    "traffic_is_ssl",
    "wait_end",
}
_ACTIONS = {
    "custom": ("custom",),
    "fcgi_pass_header": ("fcgi_pass_header",),
    "fcgi_set_param": ("fcgi_set_param",),
    "http-after-response": ("http_after_response_action",),
    "http-request": ("http_request_action",),
    "http-response": ("http_response_action",),
    "map_data_use_backend": ("map_data_use_backend_file", "map_data_use_backend_input"),
    "map_use_backend": ("map_use_backend_file",),
    "monitor_fail": ("monitor_fail_uri",),
    "tcp-request": ("tcp_request_action",),
    "tcp-response": ("tcp_response_action",),
    "use_backend": ("use_backend",),
    "use_server": ("use_server",),
}
_HEALTH_CHECKS = {"agent": ("agent_port",), "mysql": ("mysql_user",), "pgsql": ("pgsql_user",)}
_SERVERS = {
    "static": ("address",),
    "template": ("serviceName", "number"),
    "unix": ("unix_socket",),
}


def condition_fields(expression: str) -> tuple[str, ...]:
    """The fields without which the template leaves a condition out."""
    if expression in _NO_VALUE:
        return ()
    fields = [expression]
    if expression.startswith("cust_hdr"):
        fields.append(f"{expression}_name")
    if expression in ("url_param", "var"):
        fields.append(f"{expression}_value")
    if expression.startswith("sc_"):
        fields.append("sc_number")
    if expression.startswith(("sc_", "src_")):
        for name in ("gpc", "gpt"):
            if re.search(rf"{name}(_|$)", expression):
                fields.append(f"{name}_number")
    return tuple(fields)


def _haproxy(document: Document) -> Iterator[Issue]:
    haproxy = document["HAProxy/HAProxy"]
    for condition in haproxy.items("acls.acl"):
        expression = condition["expression"]
        fields = condition_fields(expression)
        if not set(fields) <= set(condition.spec.children):  # src_clr_gpc
            yield condition.issue("expression", "the plugin has no field for the value to compare")
            continue
        yield from require(condition, f"for '{expression}'", *fields)
        if expression == "http_auth" and not (
            condition["allowedUsers"] or condition["allowedGroups"]
        ):
            yield condition.issue("allowedUsers", "'http_auth' needs allowed users or groups")
    for action in haproxy.items("actions.action"):
        yield from require_for(action, "type", _ACTIONS)
        # the template looks at the request even if only responses are compressed
        if action["type"] == "compression" and not action["compression_mime_req"]:
            message = "is required for 'compression', even if only responses are compressed"
            yield action.issue("compression_mime_req", message)
    for health in haproxy.items("healthchecks.healthcheck"):
        yield from require_for(health, "type", _HEALTH_CHECKS)
        if health["type"] == "http" and health.on("http_expressionEnabled"):
            yield from require(health, "for an expression", "http_expression", "http_value")
        tcp = health["type"] == "tcp" and health.on("tcp_enabled")
        if tcp and not (health["tcp_sendValue"] or health["tcp_matchValue"]):
            yield health.issue("tcp_sendValue", "needs a value to send or to match")
    for server in haproxy.items("servers.server"):
        yield from require_for(server, "type", _SERVERS)
        frontend = document.find("HAProxy/HAProxy", "frontends.frontend", server["unix_socket"])
        if frontend and "unix@" not in frontend["bind"]:
            message = f"'{frontend['name']}' does not listen on a unix socket"
            yield server.issue("unix_socket", message)
    if haproxy.on("general.peers.enabled"):
        names = ("name1", "listen1", "port1", "name2", "listen2", "port2")
        yield from require(haproxy, "for peers", *(f"general.peers.{name}" for name in names))
    if haproxy.on("general.stats.remoteEnabled"):
        yield from require(haproxy, "for remote statistics", "general.stats.remoteBind")
    yield from _haproxy_proxies(document)


def _haproxy_proxies(document: Document) -> Iterator[Issue]:
    haproxy = document["HAProxy/HAProxy"]
    frontends = [f for f in haproxy.items("frontends.frontend") if f.on("enabled")]
    backends = {b.key: b for b in haproxy.items("backends.backend")}
    actions = {action.key: action for action in haproxy.items("actions.action")}
    errors = {error.key: error["code"] for error in haproxy.items("errorfiles.errorfile")}
    yield from unique([*frontends, *(b for b in backends.values() if b.on("enabled"))], "name")
    for frontend in frontends:
        if frontend.on("ssl_enabled"):
            if not (frontend["ssl_certificates"] or frontend["ssl_default_certificate"]):
                yield frontend.issue("ssl_certificates", "is required, or there is no TLS at all")
            if frontend.on("ssl_clientAuthEnabled") and not frontend["ssl_clientAuthCAs"]:
                message = "is required, or client certificates are not checked"
                yield frontend.issue("ssl_clientAuthCAs", message)
        targets = [(frontend, "defaultBackend", frontend["defaultBackend"])]
        for action in (actions[key] for key in frontend.parts("linkedActions")):
            if action.on("enabled") and action["type"] == "use_backend":
                targets.append((frontend, "linkedActions", action["use_backend"]))
        for owner, field, key in targets:
            if key and not backends[key].on("enabled"):
                yield owner.issue(field, f"backend '{backends[key]['name']}' is disabled")
            elif key and frontend["mode"] == "http" and backends[key]["mode"] != "http":
                message = f"backend '{backends[key]['name']}' has another mode than the frontend"
                yield owner.issue(field, message)
    for item in (*frontends, *backends.values()):
        codes = [errors[key] for key in item.parts("linkedErrorfiles")]
        if len(set(codes)) < len(codes):
            yield item.issue("linkedErrorfiles", "two of these files are for the same HTTP code")
        if item.on("basicAuthEnabled") and not (item["basicAuthUsers"] or item["basicAuthGroups"]):
            yield item.issue("basicAuthUsers", "basic_auth_enabled needs users or groups")


# Caddy: Caddy.php

_NAMED = ("httphost", "tlssni", "quicsni")
_ONLY_GLOBAL = ("any", "tls", "http", "quic")
_UDP_WRAPPER = ("dns", "openvpn", "proxy_protocol", "quicsni", "wireguard")
_LAYER4_PROTOCOLS = {"listener_wrappers": "tcp", "packet_conn_wrappers": "udp"}


def _caddy(document: Document) -> Iterator[Issue]:
    caddy = document["Caddy/Caddy"]
    if caddy["general.TlsDnsProvider"]:
        yield from require(caddy, "for a DNS provider", "general.TlsDnsApiKey")
    elif caddy["general.TlsDnsEchDomain"]:
        yield caddy.issue("general.TlsDnsEchDomain", "needs tls_dns_provider")
    if caddy["general.AuthProvider"]:
        fields = ("general.AuthToDomain", "general.AuthToUri")
        yield from require(caddy, "for an auth provider", *fields)
    yield from _caddy_domains(caddy)
    for handle in caddy.items("reverseproxy.handle"):
        if handle.on("ForwardAuth") and not caddy["general.AuthProvider"]:
            yield handle.issue("ForwardAuth", "needs caddy.auth_provider")
        subdomain = document.find("Caddy/Caddy", "reverseproxy.subdomain", handle["subdomain"])
        if subdomain and subdomain["reverse"] != handle["reverse"]:
            message = f"'{subdomain['FromDomain']}' belongs to another domain than 'reverse'"
            yield handle.issue("subdomain", message)
    for route in caddy.items("reverseproxy.layer4"):
        yield from _caddy_layer4(route)
    for header in caddy.items("reverseproxy.header"):
        if header.on("HeaderDefer") and header["HeaderUpDown"] != "header":
            yield header.issue("HeaderDefer", "is only supported for header_up_down 'header'")
        if header["HeaderType"].startswith("-"):
            for field in ("HeaderDefer", "HeaderValue", "HeaderReplace"):
                if header.filled(field):
                    yield header.issue(field, "cannot be used when a header is deleted")
    if caddy.on("general.DisableSuperuser"):
        yield from _caddy_unprivileged(caddy)
    users = {user.key: user["hash_algorithm"] for user in caddy.items("reverseproxy.basicauth")}
    for path in ("reverse", "subdomain", "handle"):
        for item in caddy.items(f"reverseproxy.{path}"):
            if len({users[key] for key in item.parts("basicauth")}) > 1:
                yield item.issue("basicauth", "all users need the same hash algorithm")


def _caddy_domains(caddy: Item) -> Iterator[Issue]:
    taken = set()
    for site in caddy.items("reverseproxy.reverse"):
        for port in [site["FromPort"]] if site["FromPort"] else ["80", "443"]:
            if (site["FromDomain"], port) in taken:
                message = f"port {port} of '{site['FromDomain']}' is already in use"
                yield site.issue("FromDomain", message)
                break
            taken.add((site["FromDomain"], port))
        if site.on("DisableTls"):
            for field in ("DnsChallenge", "AcmePassthrough", "CustomCertificate"):
                if site.filled(field):
                    yield site.issue(field, "cannot be used with disable_tls")
    for path, fields in (("reverse", ("DnsChallenge", "DynDns")), ("subdomain", ("DynDns",))):
        for site in caddy.items(f"reverseproxy.{path}"):
            for field in fields:
                if site.on(field) and not caddy["general.TlsDnsProvider"]:
                    yield site.issue(field, "needs caddy.tls_dns_provider")


def _caddy_unprivileged(caddy: Item) -> Iterator[Issue]:
    for field in ("general.HttpPort", "general.HttpsPort"):
        if int(caddy[field] or 0) < 1024:
            yield caddy.issue(field, "disable_superuser needs a port of 1024 or above")
    for path in ("reverseproxy.reverse", "reverseproxy.layer4"):
        for item in caddy.items(path):
            if 0 < int(item["FromPort"] or 0) < 1024:
                message = "has to be 1024 or above because of caddy.disable_superuser"
                yield item.issue("FromPort", message)


def _caddy_layer4(route: Item) -> Iterator[Issue]:
    matcher, kind = route["Matchers"], route["Type"]
    if matcher in _NAMED:
        yield from require(route, f"for matcher '{matcher}'", "FromDomain")
    elif route["FromDomain"] not in ("", "*"):
        yield route.issue("FromDomain", f"cannot be used with matcher '{matcher}'")
    if route.filled("TerminateTls") and matcher not in ("tlssni", "quicsni"):
        yield route.issue("TerminateTls", f"cannot be used with matcher '{matcher}'")
    if route["OriginateTls"] and not route.filled("TerminateTls"):
        yield route.issue("OriginateTls", "needs terminate_tls")
    for field in ("FromOpenvpnModes", "FromOpenvpnStaticKey"):
        if route[field] and matcher != "openvpn":
            yield route.issue(field, "needs matcher 'openvpn'")
    if kind == "global":
        yield from require(route, "for type 'global'", "FromPort")
        return
    if route["FromPort"]:
        yield route.issue("FromPort", f"cannot be used with type '{kind}'")
    if route["Protocol"] != _LAYER4_PROTOCOLS[kind]:
        yield route.issue("Protocol", f"has to be '{_LAYER4_PROTOCOLS[kind]}' for type '{kind}'")
    if matcher in _ONLY_GLOBAL:
        yield route.issue("Matchers", f"'{matcher}' needs type 'global'")
    elif kind == "packet_conn_wrappers" and matcher not in _UDP_WRAPPER:
        yield route.issue("Matchers", f"'{matcher}' cannot be used with type '{kind}'")


# Nginx: nginx.conf, http.conf, streams.conf and setup.php


def _nginx(document: Document) -> Iterator[Issue]:
    names = set()
    for server in document.items("Nginx/Nginx", "http_server"):
        first = server.parts("servername")[0]
        if first in names:
            yield server.issue("servername", f"'{first}' is the first name of another server")
        names.add(first)
        if server["listen_https_address"]:
            yield from require(server, "for listen_https_address", "certificate")
        elif not server["listen_http_address"]:
            yield server.issue("listen_http_address", "the server has no address to listen on")
        yield from _nginx_client_certificates(server)
    for server in document.items("Nginx/Nginx", "stream_server"):
        yield from _nginx_client_certificates(server)
    for location in document.items("Nginx/Nginx", "location"):
        if bool(location["authbasic"]) != bool(location["authbasicuserfile"]):
            field = "authbasicuserfile" if location["authbasic"] else "authbasic"
            yield location.issue(field, "authbasic and authbasicuserfile need each other")
    for page in document.items("Nginx/Nginx", "errorpage"):
        if not (page["pagecontent"] or page["redirect"]):
            yield page.issue("pagecontent", "needs pagecontent or redirect")
    spare = set()
    for server in document.items("Nginx/Nginx", "upstream_server"):
        if server["priority"] == "0":
            yield server.issue("priority", "nginx needs a weight of 1 or more")
        if server["no_use"] == "backup":
            spare.add(server.key)
    for upstream in document.items("Nginx/Nginx", "upstream"):
        if upstream["load_balancing_algorithm"] and spare & set(upstream.parts("serverentries")):
            message = "nginx does not support servers with 'no_use: backup' here"
            yield upstream.issue("load_balancing_algorithm", message)
    for cache in document.items("Nginx/Nginx", "cache_path"):
        yield from require(cache, "for the memory zone", "size")


def _nginx_client_certificates(server: Item) -> Iterator[Issue]:
    if server["verify_client"] != "off" and server["certificate"]:
        yield from require(server, f"for verify_client '{server['verify_client']}'", "ca")


# Squid: Proxy.php and squid.conf

_PAC_MATCHES = {
    "url_matches": ("url",),
    "hostname_matches": ("hostname",),
    "dns_domain_is": ("hostname",),
    "is_resolvable": ("hostname",),
    "destination_in_net": ("network",),
    "my_ip_in_net": ("network",),
}


def _squid(document: Document) -> Iterator[Issue]:
    squid = document["Proxy/Proxy"]
    listeners = ("interfaces", "transparentMode", "ftpInterfaces", "ftpTransparentMode")
    if squid.on("general.enabled") and not any(
        squid.filled(f"forward.{listener}") for listener in listeners
    ):
        yield squid.issue("forward.interfaces", "Squid does not start without an address to use")
    if squid.on("forward.sslbump"):
        yield from require(squid, "for sslbump", "forward.sslcertificate")
    if squid.on("forward.icap.enable") and not (
        squid["forward.icap.RequestURL"] or squid["forward.icap.ResponseURL"]
    ):
        yield squid.issue("forward.icap.RequestURL", "icap needs request_url or response_url")
    if squid.on("general.parentproxy.enabled"):
        fields = ("general.parentproxy.host", "general.parentproxy.port")
        yield from require(squid, "for a parent proxy", *fields)
        if squid.on("general.parentproxy.enableauth"):
            fields = ("general.parentproxy.user", "general.parentproxy.password")
            yield from require_given(squid, "for enableauth", *fields)
    if squid.on("forward.snmp_enable"):
        yield from require_given(squid, "for snmp_enable", "forward.snmp_password")
    if squid["general.error_pages"] == "custom":
        yield from require(squid, "for custom error pages", "error_pages.template")
    for match in squid.items("pac.match"):
        yield from require_for(match, "match_type", _PAC_MATCHES)


# Relayd: Relayd.php

_TABLE_CHECKS = {"send": ("expect",), "script": ("path",), "http": ("path",)}


def _relayd(document: Document) -> Iterator[Issue]:
    for test in document.items("Relayd/Relayd", "tablecheck"):
        yield from require_for(test, "type", _TABLE_CHECKS)
        if test["type"] == "http" and not (test["code"] or test["digest"]):
            yield test.issue("code", "type 'http' needs code or digest")
    for server in document.items("Relayd/Relayd", "virtualserver"):
        kind = server["type"]
        for field in ("transport_tablemode", "backuptransport_tablemode"):
            simple = server[field] == "least-states"
            if simple if kind == "relay" else not simple and server[field] != "roundrobin":
                yield server.issue(field, f"'{server[field]}' cannot be used for type '{kind}'")
        if kind == "redirect" and server["transport_type"] == "route":
            yield from require(server, "for transport_type 'route'", "routing_interface")
