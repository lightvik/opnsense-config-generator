"""Plugins: rules between fields, warnings and what the generator fills in by itself.

A case is: YAML, start of the expected message. An empty message means that it has to be accepted.
"""

import hashlib

import pytest
from lxml import etree

from opnsense_config_generator.checks.proxies import condition_fields
from opnsense_config_generator.prepare import _tor_hash
from opnsense_config_generator.schema import adjusted_model

from .support import errors, generate, warnings

CERTIFICATE = (
    'certs: {ca: [{description: CA, crt: "-----BEGIN CERTIFICATE-----\\nQUFB\\n'
    '-----END CERTIFICATE-----\\n"}], cert: [{description: Web, crt: '
    '"-----BEGIN CERTIFICATE-----\\nQUFB\\n-----END CERTIFICATE-----\\n"}]}\n'
)

BACKEND = "backends: [{name: b, health_check_enabled: false%s}]"
HAPROXY = [
    ("haproxy: {acls: [{name: a, expression: path_beg}]}", "haproxy.acls[0].path_beg: is requ"),
    ("haproxy: {acls: [{name: a, expression: ssl_fc}]}", ""),
    ("haproxy: {acls: [{name: a, expression: src_clr_gpc}]}", "haproxy.acls[0].expression: the pl"),
    ("haproxy: {acls: [{name: a, expression: http_auth}]}", "haproxy.acls[0].allowed_users: 'htt"),
    ("haproxy: {actions: [{name: a, type: use_backend}]}", "haproxy.actions[0].use_backend: is r"),
    ("haproxy: {actions: [{name: a, type: compression}]}", "haproxy.actions[0].compression_mime_"),
    ("haproxy: {healthchecks: [{name: h, type: agent}]}", "haproxy.healthchecks[0].agent_port: "),
    (
        "haproxy: {healthchecks: [{name: h, type: http, http_expression_enabled: true}]}",
        "haproxy.healthchecks[0].http_expression: is required",
    ),
    (
        "haproxy: {healthchecks: [{name: h, type: tcp, tcp_enabled: true}]}",
        "haproxy.healthchecks[0].tcp_send_value: needs a value",
    ),
    ("haproxy: {servers: [{name: s}]}", "haproxy.servers[0].address: is required for type 'static"),
    ("haproxy: {servers: [{name: s, type: template}]}", "haproxy.servers[0].service_name: is req"),
    ("haproxy: {peers: {enabled: true}}", "haproxy.peers.name1: is required"),
    ("haproxy: {stats: {remote_enabled: true}}", "haproxy.stats.remote_bind: is required"),
    (
        "haproxy: {frontends: [{name: x, bind: ['192.0.2.1:81']}, {name: x, bind: ['192.0.2.1:82']}"
        "]}",
        "haproxy.frontends[0].name: 'x' is used twice",
    ),
    (
        "haproxy: {frontends: [{name: f, bind: ['192.0.2.1:81'], ssl_enabled: true}]}",
        "haproxy.frontends[0].ssl_certificates: is required, or there is no TLS",
    ),
    (
        CERTIFICATE + "haproxy: {frontends: [{name: f, bind: ['192.0.2.1:81'], ssl_enabled: true,"
        " ssl_certificates: [Web], ssl_client_auth_enabled: true}]}",
        "haproxy.frontends[0].ssl_client_auth_cas: is required, or client",
    ),
    (
        "haproxy: {frontends: [{name: f, bind: ['192.0.2.1:81'], default_backend: b}], "
        + BACKEND % ", enabled: false"
        + "}",
        "haproxy.frontends[0].default_backend: backend 'b' is disabled",
    ),
    (
        "haproxy: {frontends: [{name: f, bind: ['192.0.2.1:81'], default_backend: b}], "
        + BACKEND % ", mode: tcp"
        + "}",
        "haproxy.frontends[0].default_backend: backend 'b' has another mode",
    ),
    (
        "haproxy: {frontends: [{name: f, bind: ['192.0.2.1:81'], linked_actions: [a]}], "
        "actions: [{name: a, type: use_backend, use_backend: b}], " + BACKEND % ", mode: tcp" + "}",
        "haproxy.frontends[0].linked_actions: backend 'b' has another mode",
    ),
    (
        "haproxy: {backends: [{name: b, basic_auth_enabled: true}]}",
        "haproxy.backends[0].basic_auth_users: basic_auth_enabled needs",
    ),
    (
        "haproxy: {errorfiles: [{name: a, content: x}, {name: b, content: x}],"
        " backends: [{name: b, linked_errorfiles: [a, b]}]}",
        "haproxy.backends[0].linked_errorfiles: two of these",
    ),
]

SITE = "caddy: {reverseproxy: {reverse: [{from_domain: a.example.com%s}]}}"
LAYER4 = "caddy: {reverseproxy: {layer4: [{to_domain: [192.0.2.9], to_port: 22, %s}]}}"
CADDY = [
    (SITE % "", ""),
    (SITE % ", dns_challenge: true", "caddy.reverseproxy.reverse[0].dns_challenge: needs caddy.tl"),
    (SITE % ", disable_tls: 1, custom_certificate: Web", "caddy.reverseproxy.reverse[0].custom_c"),
    (SITE % "}, {from_domain: a.example.com, from_port: 443", "caddy.reverseproxy.reverse[1].from"),
    (SITE % ", from_port: 81}, {from_domain: a.example.com, from_port: 82", ""),
    ("caddy: {tls_dns_provider: cloudflare}", "caddy.tls_dns_api_key: is required"),
    ("caddy: {tls_dns_ech_domain: a.example.com}", "caddy.tls_dns_ech_domain: needs tls_dns"),
    ("caddy: {auth_provider: authelia}", "caddy.auth_to_domain: is required"),
    (
        "caddy: {auth_provider: authelia, auth_to_domain: 192.0.2.9}",
        "caddy.auth_to_uri: is required",
    ),
    ("caddy: {disable_superuser: 1}", "caddy.http_port: disable_superuser needs a port of 1024"),
    (
        "caddy: {reverseproxy: {reverse: [{from_domain: '*.a.example.com'},"
        " {from_domain: '*.b.example.com'}],"
        " subdomain: [{reverse: '*.a.example.com', from_domain: x.a.example.com}],"
        " handle: [{reverse: '*.b.example.com', subdomain: x.a.example.com,"
        " to_domain: [192.0.2.9]}]}}",
        "caddy.reverseproxy.handle[0].subdomain: 'x.a.example.com' belongs to another",
    ),
    (
        "caddy: {reverseproxy: {reverse: [{from_domain: a.example.com}],"
        " handle: [{reverse: a.example.com, to_domain: [192.0.2.9], forward_auth: true}]}}",
        "caddy.reverseproxy.handle[0].forward_auth: needs caddy.auth_provider",
    ),
    (
        "caddy: {reverseproxy: {header: [{header_type: '-Server', header_value: x}]}}",
        "caddy.reverseproxy.header[0].header_value: cannot be used",
    ),
    (LAYER4 % "from_port: 2222, matchers: ssh, type: global", ""),
    (LAYER4 % "matchers: ssh, type: global", "caddy.reverseproxy.layer4[0].from_port: is require"),
    (LAYER4 % "matchers: tlssni", "caddy.reverseproxy.layer4[0].from_domain: is required for matc"),
    (LAYER4 % "matchers: any", "caddy.reverseproxy.layer4[0].matchers: 'any' needs type 'global'"),
    (LAYER4 % "matchers: ssh, protocol: udp", "caddy.reverseproxy.layer4[0].protocol: has to be"),
    (LAYER4 % "matchers: ssh, from_port: 1", "caddy.reverseproxy.layer4[0].from_port: cannot be"),
]

LISTEN = "{servername: [a.example.com], listen_http_address: ['192.0.2.1:81']}"
NGINX = [
    (f"nginx: {{http_server: [{LISTEN}]}}", ""),
    (f"nginx: {{http_server: [{LISTEN}, {LISTEN}]}}", "nginx.http_server[1].servername: 'a.exam"),
    ("nginx: {http_server: [{servername: [a.example.com]}]}", "nginx.http_server[0].listen_http_"),
    (
        "nginx: {http_server: [{servername: [a.example.com],"
        " listen_https_address: ['192.0.2.1:444']}]}",
        "nginx.http_server[0].certificate: is required",
    ),
    (
        CERTIFICATE + "nginx: {http_server: [{servername: [a.example.com], certificate: Web,"
        " listen_https_address: ['192.0.2.1:444'], verify_client: 'on'}]}",
        "nginx.http_server[0].ca: is required for verify_client 'on'",
    ),
    (
        "nginx: {location: [{description: l, urlpattern: /, authbasic: Staff}]}",
        "nginx.location[0].authbasicuserfile: authbasic and",
    ),
    (
        "nginx: {upstream_server: [{description: a, server: 192.0.2.9, port: 80, priority: 0}]}",
        "nginx.upstream_server[0].priority: nginx needs a weight",
    ),
    (
        "nginx: {upstream_server: [{description: a, server: 192.0.2.9, port: 80, priority: 1,"
        " no_use: backup}], upstream: [{description: u, serverentries: [a],"
        " load_balancing_algorithm: ip_hash}]}",
        "nginx.upstream[0].load_balancing_algorithm: nginx does not support",
    ),
    ("nginx: {errorpage: [{name: e, statuscodes: [404]}]}", "nginx.errorpage[0].pagecontent: need"),
]

SQUID = [
    ("squid: {forward: {sslbump: true}}", "squid.forward.sslcertificate: is required"),
    ("squid: {forward: {icap: {enable: true}}}", "squid.forward.icap.request_url: icap needs"),
    ("squid: {parentproxy: {enabled: true}}", "squid.parentproxy.host: is required"),
    ("squid: {forward: {snmp_enable: true}}", "squid.forward.snmp_password: is required"),
    ("squid: {error_pages: custom}", "squid.error_pages_template: is required"),
    ("squid: {enabled: true}", "squid.forward.interfaces: Squid does not start without"),
    ("squid: {pac: {match: [{name: m, match_type: url_matches}]}}", "squid.pac.match[0].url: is r"),
]

RELAYD_SERVER = (
    "relayd: {host: [{name: h, address: 192.0.2.9}], table: [{name: t, hosts: [h]}],"
    " tablecheck: [{name: c, type: tcp}], virtualserver: [{name: v, listen_address: 192.0.2.1,"
    " listen_startport: 81, transport_table: t, transport_tablecheck: c, %s}]}"
)
RELAYD = [
    (RELAYD_SERVER % "type: redirect", ""),
    (RELAYD_SERVER % "type: relay, transport_tablemode: least-states", "relayd.virtualserver[0]."),
    (RELAYD_SERVER % "type: redirect, transport_tablemode: hash", "relayd.virtualserver[0].transp"),
    ("relayd: {tablecheck: [{name: c, type: send}]}", "relayd.tablecheck[0].expect: is required"),
    ("relayd: {tablecheck: [{name: c, type: http, path: /}]}", "relayd.tablecheck[0].code: type "),
]

FRR = [
    ("frr: {static: {routes: [{network: 198.51.100.0/24}]}}", "frr.static.routes[0].gateway: nee"),
    (
        "frr: {static: {routes: [{network: 198.51.100.0/24, gateway: '2001:db8::1'}]}}",
        "frr.static.routes[0].gateway: does not fit",
    ),
    ("frr: {static: {routes: [{network: 198.51.100.0/24, interfacename: lan}]}}", ""),
    (
        "frr: {bfd: {neighbors: [{address: '2001:db8::1', multihop: true}]}}",
        "frr.bfd.neighbors[0].multihop: is only supported for IPv4",
    ),
    ("frr: {bgp: {neighbors: [{address: 192.0.2.9}]}}", "frr.bgp.neighbors[0].remoteas: needs"),
    ("frr: {bgp: {neighbors: [{address: 192.0.2.9, remoteas: 64512}]}}", ""),
    (
        "frr: {bgp: {neighbors: [{address: 192.0.2.9, peergroup: g}],"
        " peergroups: [{name: g, remoteas: 64512}]}}",
        "",
    ),
    (
        "frr: {bgp: {prefixlists: [{name: p, version: IPv6, seqnumber: 10, action: permit,"
        " network: 192.0.2.0/24}]}}",
        "frr.bgp.prefixlists[0].version: does not fit",
    ),
    (
        "frr: {ospf: {interfaces: [{interfacename: lan, authtype: message-digest}]}}",
        "frr.ospf.interfaces[0].authkey: is required",
    ),
    (
        "frr: {ospf: {areas: [{id: 0.0.0.0}], networks: [{ipaddr: 192.0.2.0, netmask: 26,"
        " area: 0.0.0.0}], interfaces: [{interfacename: lan, area: 0.0.0.0}]}}",
        "frr.ospf.interfaces[0].area: cannot be combined",
    ),
]

DHCP4 = "isc_dhcp: {dhcp4: {lan: {enabled: true, range: {from: 192.0.2.%s, to: 192.0.2.%s}%s}}}"
LAN6 = "interfaces: {lan: {ipaddrv6: '2001:db8:1::1/64'}}\n"
ISC_DHCP = [
    (DHCP4 % (10, 20, ""), ""),
    ("isc_dhcp: {dhcp4: {opt9: {enabled: true}}}", "isc_dhcp.dhcp4.opt9"),
    (DHCP4 % (20, 10, ""), "isc_dhcp.dhcp4.lan.range.to: is lower than"),
    (DHCP4 % (10, 200, ""), "isc_dhcp.dhcp4.lan.range.from: the range is not part of 192.0.2.0/26"),
    (DHCP4 % (0, 20, ""), "isc_dhcp.dhcp4.lan.range.from: '192.0.2.0' is the address of the net"),
    (DHCP4 % (10, 63, ""), "isc_dhcp.dhcp4.lan.range.to: '192.0.2.63' is the broadcast address"),
    (
        DHCP4 % (10, 20, ", pool: [{range: {from: 192.0.2.15, to: 192.0.2.30}}]"),
        "isc_dhcp.dhcp4.lan.pool[0].range.from: overlaps with",
    ),
    (DHCP4 % (10, 20, ", gateway: 198.51.100.1"), "isc_dhcp.dhcp4.lan.gateway: '198.51.100.1' is"),
    (DHCP4 % (10, 20, ", gateway: none"), ""),
    (DHCP4 % (10, 20, ", omapi: true"), "isc_dhcp.dhcp4.lan.omapiport: is required"),
    (DHCP4 % (10, 20, ", maxleasetime: 60, defaultleasetime: 90"), "isc_dhcp.dhcp4.lan.maxleaset"),
    (DHCP4 % (10, 20, ", ddnsdomainkey: QUFB"), "isc_dhcp.dhcp4.lan.ddnsdomainkeyname: is requir"),
    (
        DHCP4 % (10, 20, ", numberoptions: [{number: 150, type: ip-address, value: 1..3}]"),
        "isc_dhcp.dhcp4.lan.numberoptions[0].value: '1..3' is no ip-address",
    ),
    (
        DHCP4 % (10, 20, ", numberoptions: [{number: 150, type: signed integer 8, value: 200}]"),
        "isc_dhcp.dhcp4.lan.numberoptions[0].value: '200' is no signed integer 8",
    ),
    (
        DHCP4 % (10, 20, ", numberoptions: [{number: 150, type: string, value: '01:0a:ff'}]"),
        "",
    ),
    (
        DHCP4 % (10, 20, ", staticmap: [{ipaddr: 192.0.2.40}]"),
        "isc_dhcp.dhcp4.lan.staticmap[0].mac: needs mac or cid",
    ),
    (
        DHCP4 % (10, 20, ", staticmap: [{mac: '02:00:00:00:00:01', ipaddr: 198.51.100.4}]"),
        "isc_dhcp.dhcp4.lan.staticmap[0].ipaddr: '198.51.100.4' is not part of",
    ),
    (
        "virtualip: [{mode: carp, interface: lan, address: 192.0.2.15/26, vhid: 1, password: abc}]"
        "\n" + DHCP4 % (10, 20, ""),
        "isc_dhcp.dhcp4.lan.range.from: the range contains the virtual IP",
    ),
    ("isc_dhcp: {dhcp6: {lan: {enabled: true}}}", "isc_dhcp.dhcp6.lan.enabled: 'lan' has no st"),
    (
        LAN6 + "isc_dhcp: {dhcp6: {lan: {enabled: true, range: {from: '2001:db8:1::10'}}}}",
        "isc_dhcp.dhcp6.lan.range.from: a range needs both ends",
    ),
    (
        LAN6 + "isc_dhcp: {dhcp6: {lan: {enabled: true, range: {from: '2001:db8:1::10',"
        " to: '2001:db8:1::99'}, staticmap: [{duid: '00:01:00:01:02:03',"
        " ipaddrv6: '2001:db8:1::20'}]}}}",
        "isc_dhcp.dhcp6.lan.staticmap[0].ipaddrv6: '2001:db8:1::20' is part of the dynamic range",
    ),
]

OTHERS = [
    ("telegraf: {output: {influx_enable: true}}", "telegraf.output.influx_url: is required for "),
    ("telegraf: {input: {ping: true}}", "telegraf.input.ping_hosts: is required"),
    ("zabbix_proxy: {enabled: true}", "zabbix_proxy.server: is required"),
    ("cloudflared: {enabled: true}", "cloudflared.token: is required"),
    ("ntopng: {enabled: true}", "ntopng.interface: is required"),
    ("postfix: {smtpauth_enabled: true}", "postfix.relayhost: is required"),
    ("mdns_repeater: {enabled: true, interfaces: [lan]}", "mdns_repeater.interfaces: needs two t"),
    ("tor: {enabled: true}", "tor.control_port_password: is required for control_port"),
    ("tor: {enabled: true, control_port: ''}", ""),
    ("maltrail: {server: {enabled: true}}", "maltrail.adminpassword: is required"),
    ("freeradius: {ldap_enabled: true}", "freeradius.ldap.server: is required"),
    ("freeradius: {mysql: true}", "freeradius.mysqlpassword: is required"),
    (
        "freeradius: {proxy: {homeservers: [{name: h, ipaddr: 192.0.2.9}]}}",
        "freeradius.proxy.homeservers[0].secret: is required for a home server, the default is pub",
    ),
    (
        "freeradius: {proxy: {homeservers: [{name: h, secret: abc}]}}",
        "freeradius.proxy.homeservers[0].ipaddr: is required for addresstype 'ipv4'",
    ),
    (
        "freeradius: {proxy: {homeservers: [{name: h, secret: abc, ipaddr: 192.0.2.9,"
        " type: authacct}]}}",
        "freeradius.proxy.homeservers[0].type: FreeRADIUS does not know",
    ),
    (
        "freeradius: {proxy: {homeserverpools: [{name: p, homeservers: [x]}]}}",
        "freeradius.proxy.homeserverpools[0].homeservers: ",
    ),
    (
        "ddclient: {accounts: [{service: cloudflare, hostnames: [a.example.com], checkip: if}],"
        " backend: ddclient}",
        "ddclient.accounts[0].checkip: 'if' needs backend 'opnsense'",
    ),
    (
        "ddclient: {accounts: [{service: custom, protocol: get, server: a.example.com,"
        " hostnames: [a.example.com], checkip: if}]}",
        "ddclient.accounts[0].server: needs the URL",
    ),
    ("nut: {enable: true}", "nut.account.admin_password: is required"),
    ("upnp: {enabled: true, ext_iface: wan, iface_array: [lan]}", "upnp.enable_upnp: needs"),
    (
        "upnp: {enabled: true, enable_upnp: true, ext_iface: wan, iface_array: [wan]}",
        "upnp.iface_array: 'wan' is no internal interface",
    ),
    (
        "upnp: {enabled: true, enable_upnp: true, ext_iface: wan, iface_array: [lan], upload: 9}",
        "upnp.download: is required with upload",
    ),
    ("igmp_proxy: [{ifname: lan, type: downstream, address: 192.0.2.0/26}]", "igmp_proxy[0].type"),
    ("rspamd: {rate_limit: {to: {count: 5, time: ''}}}", "rspamd.rate_limit."),
]


@pytest.mark.parametrize(
    ("extra", "message"),
    [*HAPROXY, *CADDY, *NGINX, *SQUID, *RELAYD, *FRR, *ISC_DHCP, *OTHERS],
)
def test_rules(extra: str, message: str) -> None:
    found = errors(extra)
    if message:
        assert any(issue.startswith(message) for issue in found), found
    else:
        assert found == []


def test_every_haproxy_condition_is_known() -> None:
    """The rule derives the names of the fields, so each expression needs matching ones."""
    condition = adjusted_model("HAProxy/HAProxy").children["acls"].children["acl"]
    expressions = condition.children["expression"].options
    wrong = [e for e in expressions if not set(condition_fields(e)) <= set(condition.children)]
    assert wrong == ["src_clr_gpc"]


HAPROXY_FRONTEND = (
    "haproxy: {enabled: true, frontends: [{name: f, bind: ['192.0.2.1:%s']}]}\n"
    "system: {firmware: {plugins: [os-haproxy]}, webgui: {%s}}"
)


@pytest.mark.parametrize(
    ("extra", "message"),
    [
        ("haproxy: {frontends: []}", "haproxy: has no effect without 'enabled: true'"),
        ("ntopng: {enabled: true, interface: [lan]}", "ntopng.enabled: does not work without 're"),
        ("postfix: {enabled: true, antispam: {enable_rspamd: true}}", "without 'rspamd.enabled: t"),
        (
            HAPROXY_FRONTEND % (443, ""),
            "haproxy.frontends[0].bind: the web interface uses port 443",
        ),
        (HAPROXY_FRONTEND % (80, ""), "haproxy.frontends[0].bind: the web interface uses port 80"),
        ("caddy: {enabled: true}", "caddy.https_port: the web interface uses port 443"),
        (
            "nginx: {enabled: true, http_server: [{servername: [a], listen_http_address: ['80']}]}",
            "nginx.http_server[0].listen_http_address: the web interface uses port 80",
        ),
        (
            "haproxy: {acls: [{name: a, expression: path_dir, path_dir: x}]}",
            "haproxy.acls[0].expression: os-haproxy loses the value",
        ),
        (
            "haproxy: {servers: [{name: a, address: app.example.com, enabled: true}]}",
            "haproxy.servers[0].address: HAProxy does not start while 'app.example.com' cannot be",
        ),
        (
            "haproxy: {resolvers: [{name: r}], servers: [{name: a, address: 192.0.2.9,"
            " linked_resolver: r}]}",
            "haproxy.servers[0].linked_resolver: only used for type 'template'",
        ),
        (
            "nginx: {enabled: true, upstream_server: [{description: a, server: app.example.com,"
            " port: 80, priority: 1}]}",
            "nginx.upstream_server[0].server: nginx does not start while 'app.example.com'",
        ),
        (LAYER4 % "from_port: 2222, matchers: ssh, type: global", "caddy.reverseproxy.layer4: has"),
        (
            "frr: {bgp: {neighbors: [{address: '2001:db8::1', remoteas: 1, updatesource: lan}]}}",
            "frr.bgp.neighbors[0].updatesource: ignored, it is only used for IPv4",
        ),
        (
            "frr: {bgp: {neighbors: [{address: 192.0.2.9, remoteas: 1, keepalive: 10}]}}",
            "frr.bgp.neighbors[0].keepalive: ignored without holddown",
        ),
        (
            "kea: {dhcp4: {enabled: true, interfaces: [lan]}}\n" + DHCP4 % (10, 20, ""),
            "isc_dhcp.dhcp4.lan.enabled: Kea serves 'lan' as well",
        ),
        (
            DHCP4 % (10, 20, ", ddnsupdate: true"),
            "isc_dhcp.dhcp4.lan.ddnsupdate: needs ddnsdomain and",
        ),
        (
            "interfaces: {wan: {ipaddrv6: dhcp6}, lan: {ipaddrv6: track6, track6_interface: wan}}\n"
            "isc_dhcp: {dhcp6: {lan: {enabled: true}}}",
            "isc_dhcp.dhcp6.lan.enabled: ignored for a tracked prefix",
        ),
        (
            "tor: {enabled: true, control_port: '', hidden_services: [{name: a}]}",
            "tor.hidden_services[0].name: has no port",
        ),
        ("clamav: {enabled: true, fc_enabled: false}", "ClamAV does not start without signatures"),
        ("clamav: {enabled: true, fc_enabled: true}", "run 'configctl clamav start'"),
        ("rspamd: {headerscore: 5}", "rspamd.headerscore: ignored without subjectscore"),
        (
            "zerotier: {networks: [{network_id: 8056c2e21c000001}]}",
            "zerotier.networks[0].enabled: has no effect",
        ),
        (
            "zerotier: {networks: [{network_id: 8056c2e21c000001, enabled: true}]}",
            "run 'configctl zerotier join 8056c2e21c000001' once",
        ),
    ],
)
def test_settings_without_effect(extra: str, message: str) -> None:
    found = warnings(extra)
    assert any(message in warning for warning in found), found


@pytest.mark.parametrize(
    "extra",
    [
        "servers: [{name: a, address: '2001:db8::9'}]",
        "servers: [{name: a, address: app.example.com, enabled: false}]",
        "servers: [{name: a, address: app.example.com}], defaults: {init_addr: [last, none]}",
    ],
)
def test_haproxy_servers_that_do_not_hold_it_up(extra: str) -> None:
    assert not [w for w in warnings(f"haproxy: {{enabled: true, {extra}}}") if "resolved" in w]


@pytest.mark.parametrize(
    ("port", "webgui"),
    [(8443, ""), (443, "port: 4443"), (80, "disablehttpredirect: true"), (443, "protocol: http")],
)
def test_free_ports(port: int, webgui: str) -> None:
    assert warnings(HAPROXY_FRONTEND % (port, webgui)) == []


def _text(root: etree._Element, path: str) -> str:
    text = root.findtext(path)
    assert text, path
    return text


def test_passwords_are_stored_the_way_the_plugin_reads_them() -> None:
    root = generate(
        "maltrail: {adminpassword: secret}\n"
        "tor: {control_port_password: secret}\n"
        "caddy: {reverseproxy: {basicauth: [{basicauthuser: admin, basicauthpass: secret}]}}"
    )
    maltrail = _text(root, "OPNsense/maltrail/general/adminpassword")
    assert maltrail == hashlib.sha256(b"secret").hexdigest()
    assert _text(root, ".//basicauthpass").startswith("$2y$11$")
    tor = bytes.fromhex(_text(root, ".//control_port_password_hashed").removeprefix("16:"))
    assert (len(tor), tor[8]) == (29, 0x60)


def test_tor_password_hash() -> None:
    """Calculated by 'tor --hash-password secret'."""
    expected = "16:C9322A71294F276860A173663CF8174E8444315068514BDBF0CD41B909"
    assert _tor_hash("secret", bytes.fromhex(expected[3:19])) == expected


@pytest.mark.parametrize("value", ["$2y$11$abc", "$2a$14$abc"])
def test_password_hashes_are_kept(value: str) -> None:
    user = f"{{basicauthuser: admin, basicauthpass: {value}}}"
    root = generate(f"caddy: {{reverseproxy: {{basicauth: [{user}]}}}}")
    assert _text(root, ".//basicauthpass") == value


def test_nested_entries_are_stored_in_a_list_of_their_own() -> None:
    root = generate(
        "nginx: {ip_acl: [{description: a, default_action: deny,"
        " entries: [{network: 192.0.2.0/24, action: allow}, {network: 192.0.2.9, action: deny}]}]}"
    )
    entries = root.findall("OPNsense/Nginx/ip_acl_item")
    assert [entry.findtext("network") for entry in entries] == ["192.0.2.0/24", "192.0.2.9"]
    assert _text(root, "OPNsense/Nginx/ip_acl/data") == ",".join(e.get("uuid", "") for e in entries)


def test_haproxy_maintenance_jobs() -> None:
    root = generate("haproxy: {cronjobs: {reload_service: true}}")
    job = root.find("OPNsense/cron/jobs/job")
    assert job is not None
    assert (job.findtext("command"), job.findtext("origin")) == ("haproxy reload", "HAProxy")
    assert _text(root, ".//cronjobs/reloadServiceCron") == job.get("uuid")


@pytest.mark.parametrize(
    ("name", "accepted"),
    [("app.example.com", True), ("https://app.example.com", True), ("app", False)],
)
def test_entries_are_found_by_their_main_field(name: str, accepted: bool) -> None:
    """OPNsense displays 'https://app.example.com ' for this domain."""
    found = errors(
        "caddy: {reverseproxy: {reverse: [{from_domain: app.example.com}],"
        f" handle: [{{reverse: '{name}', to_domain: [192.0.2.9]}}]}}}}"
    )
    assert (found == []) == accepted, found


def test_a_main_field_used_twice_needs_the_full_name() -> None:
    sites = (
        "{from_domain: a.example.com, from_port: 81}, {from_domain: a.example.com, from_port: 82}"
    )
    handle = (
        "caddy: {reverseproxy: {reverse: [%s], handle: [{reverse: %s, to_domain: [192.0.2.9]}]}}"
    )
    assert "several entries are called" in errors(handle % (sites, "a.example.com"))[0]
    assert errors(handle % (sites, "'https://a.example.com 82'")) == []


def test_lines_of_a_prefix_list_share_their_name() -> None:
    root = generate(
        "frr: {bgp: {neighbors: [{address: 192.0.2.9, remoteas: 1, linked_prefixlist_in: p}],"
        " prefixlists: [{name: p, seqnumber: 20, action: deny, network: any},"
        " {name: p, seqnumber: 10, action: permit, network: 192.0.2.0/24}]}}"
    )
    uuids = [entry.get("uuid") for entry in root.iter("prefixlist")]
    assert _text(root, ".//linkedPrefixlistIn") in uuids


@pytest.mark.parametrize(
    ("extra", "name"),
    [
        ("tinc: {networks: [{name: n, id: 1, %s}]}", "tinc"),
        ("openconnect: {enabled: true, server: a.example.com, user: a, password: b}", "ocvpn"),
        ("tayga: {enabled: true}", "tayga"),
    ],
)
def test_interfaces_of_plugins_can_be_used_in_rules(extra: str, name: str) -> None:
    rule = "\nfilter: {rules: [{interface: %s}]}"
    if "%s" in extra:
        extra %= (
            "hostname: a, extaddress: a.example.com, privkey: a, pubkey: b,"
            " intaddress: 192.168.77.1/24, subnet: 192.0.2.0/26"
        )
    assert errors(extra + rule % name) == []
    assert "unknown interface" in errors(rule % name)[0]


@pytest.mark.parametrize(
    ("address", "source"),
    [
        ("ipaddr: 192.0.2.9", "0.0.0.0"),
        ("addresstype: ipv6, ipaddr6: '2001:db8::1'", "::"),
        ("ipaddr: 192.0.2.9, sourceip: 192.0.2.1", "192.0.2.1"),
    ],
)
def test_radius_proxy_has_no_empty_lines(address: str, source: str) -> None:
    root = generate(
        f"freeradius: {{proxy: {{homeservers: [{{name: a, secret: b, {address}}}],"
        " homeserverpools: [{name: p, homeservers: [a]}]}}"
    )
    assert _text(root, ".//homeserver/sourceip") == source
    assert _text(root, ".//homeserverpool/virtualserver") == "default"
