"""Rules between fields. Every case is something OPNsense refuses or silently ignores.

A case is: YAML, start of the expected message. An empty message means that it has to be accepted.
"""

import base64

import pytest

from .support import errors, warnings

SYSTEM = [
    ("system: {adaptivestart: 100}", "system.adaptivestart: adaptivestart and adaptiveend"),
    ("system: {syncookies: adaptive}", "system.syncookies: 'adaptive' needs a start"),
    (
        "system: {syncookies: adaptive, syncookies_adaptstart: 10, syncookies_adaptend: 50}",
        "system.syncookies_adaptstart: has to be higher",
    ),
    (
        "system: {authservers: [{name: R, type: radius, host: 192.0.2.10}]}",
        "system.authservers[0].radius_secret: is required for type 'radius'",
    ),
    ("system: {firmware: {subscription: abc}}", "system.firmware.subscription: is no subscr"),
    ("system: {firmware: {plugins: [bind]}}", "system.firmware.plugins: "),
    ("schedules: [{name: S}]", "schedules[0].timerange: at least one"),
    (
        "schedules: [{name: S, timerange: [{hour: 8:00-9:00}]}]",
        "schedules[0].timerange[0].position: set either",
    ),
    ("certs: {settings: {enable_config_constraints: true}}", "certs.settings.enable_config_c"),
]

GIF = "gifs: [{gifif: gif0, remote_addr: 203.0.113.9, %s}]"
INTERFACES = [
    ("interfaces: {lan: {if: vtnet0}}", "interfaces.wan.if: device 'vtnet0' is assigned twice"),
    ("taps: [{device_id: -1, description: x}]", "taps[0].device_id: -1 is out of range (1..any)"),
    ("loopbacks: [{device_id: 0, description: x}]", "loopbacks[0].device_id: 0 is out of range"),
    ("vxlans: [{device_id: 0, vxlanid: 5, vxlanlocal: 192.0.2.1}]", "vxlans[0].device_id: 0 is o"),
    (GIF % "local_interface: '0'", "gifs[0].local_interface: unknown interface '0'"),
    (GIF % "local_interface: wan", ""),
    (GIF % "local_interface: wan_vip1", "gifs[0].local_interface: unknown interface 'wan_vip1'"),
    (GIF % "local_address: 203.0.113.0/24", "gifs[0].local_address: '203.0.113.0/24' is not a v"),
    (GIF % "tunnel_remote_net: 30", "gifs[0].local_interface: set either local_interface or loc"),
    ("staticroutes: [{network: any, gateway: GW}]", "staticroutes[0].network: 'any' is not a val"),
    ("ppps: [{type: ppp, ports: [/dev/cuaU0.0]}]", ""),
    ("ppps: [{type: ppp, ports: [cuaU0]}]", "ppps[0].ports: 'cuaU0' is no serial port"),
    ("interfaces: {opt1: {if: 10.0.0.0/8}}", "interfaces.opt1.if: '10.0.0.0/8' is no device name"),
    ("interfaces: {opt1: {if: vtnet2, ipaddr: 192.0.2.99}}", "interfaces.opt1.ipaddr: needs a pr"),
    ("interfaces: {opt1: {if: vtnet2, subnet: 24}}", "interfaces.opt1.subnet: requires an addr"),
    ("interfaces: {opt1: {if: vtnet2, ipaddr: 2001:db8::1/64}}", "interfaces.opt1.ipaddr: '2001"),
    ("interfaces: {opt1: {if: vtnet2, ipaddr: static}}", "interfaces.opt1.ipaddr: 'static' is ne"),
    ("interfaces: {opt1: {if: vtnet2, ipaddrv6: dhcp}}", "interfaces.opt1.ipaddrv6: 'dhcp' is ne"),
    ("interfaces: {opt1: {if: vtnet2, ipaddr: pppoe}}", "interfaces.opt1.ipaddr: 'pppoe' requ"),
    (
        "interfaces: {opt1: {if: wg0, ipaddr: 192.0.2.99/32}}\n"
        "wireguard: {servers: [{name: w, privkey: QUFB, instance: 0}]}",
        "interfaces.opt1.ipaddr: device 'wg0' brings its own",
    ),
    (
        "interfaces: {lan: {gateway: GW}}\n"
        "gateways: [{name: GW, interface: wan, gateway: 203.0.113.1}]",
        "interfaces.lan.gateway: 'GW' belongs to interface 'wan'",
    ),
    ("interfaces: {opt1: {if: vtnet2, ipaddrv6: track6}}", "interfaces.opt1.track6_interface: "),
    (
        "interfaces: {opt1: {if: vtnet2, ipaddrv6: track6, track6_interface: wan}}",
        "interfaces.opt1.track6_interface: 'wan' does not receive a prefix",
    ),
    (
        "interfaces: {wan: {ipaddrv6: dhcp6}, opt1: {if: vtnet2, ipaddrv6: track6,"
        " track6_interface: wan, track6_prefix_id: 1}}",
        "interfaces.opt1.track6_prefix_id: 1 is outside of the prefix, 'wan' needs a larger",
    ),
    (
        "interfaces: {wan: {ipaddrv6: dhcp6, dhcp6_ia_pd_len: 4},"
        " lan: {ipaddrv6: track6, track6_interface: wan},"
        " opt1: {if: vtnet2, ipaddrv6: track6, track6_interface: wan}}",
        "interfaces.opt1.track6_prefix_id: 0 is already used by 'lan'",
    ),
    (
        "vlans: [{if: vtnet1, tag: 5, vlanif: vtnet1_vlan5},"
        " {if: vtnet1_vlan5, tag: 6, vlanif: qinq01}]",
        "",
    ),
    ("vlans: [{if: vtnet1, tag: 5, vlanif: vlan5}]", "vlans[0].vlanif: 'vlan5' has to look like"),
    ("laggs: [{laggif: lagg0, members: [vtnet1]}]", "laggs[0].members: 'vtnet1' is assigned to"),
    ("bridges: [{bridgeif: bridge0, members: [lan], stp: [wan]}]", "bridges[0].stp: 'wan' is not"),
    (
        "vxlans: [{device_id: 1, vxlanid: 5, vxlanlocal: 192.0.2.1}]",
        "vxlans[0].vxlanremote: set either",
    ),
]

WLAN = "wireless: [{if: ath0, cloneif: ath0_wlan1, use_common: true, ssid: x, %s}]"
WPA = WLAN % "mode: %s, wpa: {enabled: true, wpa_mode: 2, %s}"
WIRELESS = [
    (WLAN % "mode: hostap", ""),
    (WLAN % "use_common: false", "wireless[0].use_common: exactly one entry for 'ath0'"),
    (WLAN % "cloneif: ath0", "wireless[0].cloneif: 'ath0' has to look like 'ath0_wlan1'"),
    (WLAN % "cloneif: ath1_wlan1", "wireless[0].cloneif: 'ath1_wlan1' has to look like"),
    (WLAN % "if: iwlwifi0, cloneif: iwlwifi0_wlan12", ""),
    (WLAN % "if: iwlwifi0, cloneif: iwlwifi0_wlan123", "wireless[0].cloneif: 'iwlwifi0_wlan123'"),
    (
        WLAN % "}, {if: ath0, cloneif: ath0_wlan1",
        "wireless[1].cloneif: 'ath0_wlan1' is used by two entries",
    ),
    (
        "interfaces: {opt1: {if: ath0}}\n" + WLAN % "mode: hostap",
        "interfaces.opt1.if: 'ath0' is only the adapter",
    ),
    ("interfaces: {opt1: {if: ath0_wlan1}}\n" + WLAN % "mode: hostap", ""),
    ("interfaces: {opt1: {if: ath0_wlan2}}", "interfaces.opt1.if: device 'ath0_wlan2' is not def"),
    (WLAN % "ssid: ''", ""),
    (WLAN % "mode: hostap, ssid: ''", "wireless[0].ssid: is required"),
    (WLAN % f"ssid: {'я' * 16}", ""),
    (WLAN % f"ssid: {'я' * 16}x", "wireless[0].ssid: must not be longer than 32 bytes"),
    (WLAN % "ssid: 0xCafe", "wireless[0].ssid: ifconfig gives '0x' at the start a special"),
    (WLAN % "ssid: '1:net'", "wireless[0].ssid: ifconfig gives '1:' at the start a special"),
    (WLAN % "regcountry: KZ, regdomain: etsi", ""),
    (WLAN % "regcountry: XX", "wireless[0].regcountry: 'XX' is not"),
    (WLAN % "regdomain: abc", "wireless[0].regdomain: 'abc' is not"),
    (WLAN % "wep: {enabled: true}", "wireless[0].wep.keys: is required"),
    (WLAN % "wep: {enabled: true, keys: [abcde, 0x0102030405]}", ""),
    (WLAN % "wep: {keys: [abcd]}", "wireless[0].wep.keys: a WEP key has 5 or 13"),
    (WLAN % "wep: {enabled: true, keys: [a1234, b1234, c1234, d1234, e1234]}", "at most four"),
    (WPA % ("adhoc", "passphrase: 12345678"), "wireless[0].wpa.enabled: is not applied in the"),
    (WPA % ("hostap", ""), "wireless[0].wpa.passphrase: has to have 8 to 63"),
    (WPA % ("bss", "passphrase: 1234567"), "wireless[0].wpa.passphrase: has to have 8 to 63"),
    (WPA % ("hostap", f"passphrase: {'a' * 64}"), "wireless[0].wpa.passphrase: has to have 8 to"),
    (WPA % ("bss", "passphrase: 12345678"), ""),
    (WPA % ("hostap", "wpa_key_mgmt: WPA-EAP"), "wireless[0].wpa.ieee8021x: is required"),
    (
        WPA % ("hostap", "wpa_key_mgmt: WPA-EAP, ieee8021x: true"),
        "wireless[0].auth_server_addr: is required",
    ),
    (WPA % ("bss", "wpa_key_mgmt: WPA-EAP"), "wireless[0].wpa.identity: is required for PEAP"),
    (WPA % ("bss", "wpa_key_mgmt: WPA-EAP, identity: a, passphrase: b"), ""),
    (
        WPA % ("bss", "wpa_key_mgmt: WPA-EAP, wpa_eap_method: TLS, identity: a"),
        "wireless[0].wpa.wpa_eap_cltcertref: is required for TLS",
    ),
]

VIP = "virtualip: [{interface: lan, mode: carp, address: 192.0.2.60/26, vhid: 1, password: x%s}]"
VIRTUAL_IPS = [
    (VIP % "", ""),
    ("virtualip: [{interface: lan, mode: carp, address: 192.0.2.60/26}]", "virtualip[0].password"),
    (
        "virtualip: [{interface: lan, mode: carp, address: 192.0.2.60/26}]",
        "virtualip[0].vhid: is r",
    ),
    ("virtualip: [{interface: lan, address: 192.0.2.60}]", "virtualip[0].address: needs a prefix"),
    ("virtualip: [{interface: lan, address: 192.0.2.60/33}]", "virtualip[0].prefix: /33 is not"),
    ("virtualip: [{interface: lan, address: 192.0.2.1/26}]", "virtualip[0].address: '192.0.2.1' i"),
    ("virtualip: [{interface: lan, address: 192.0.2.63/26}]", "virtualip[0].address: '192.0.2.63'"),
    (
        "virtualip: [{interface: lan, mode: proxyarp, address: 192.0.2.17/28}]",
        "virtualip[0].address: has to be the network address 192.0.2.16/28",
    ),
    (
        VIP % "}, {interface: lan, mode: carp, address: 192.0.2.61/26, vhid: 1, password: x",
        "virtualip[1].vhid: 1 is already used on interface 'lan'",
    ),
    (VIP % "}, {interface: wan, mode: carp, address: 203.0.113.5/28, vhid: 1, password: x", ""),
    (VIP % "}, {interface: lan, address: 192.0.2.61/26, vhid: 1", ""),
    (VIP % "}, {interface: lan, address: 192.0.2.61/26, vhid: 2", "virtualip[1].vhid: there is no"),
    (VIP % ", peer6: '2001:db8::1'", "virtualip[0].peer6: does not match the address family"),
    (VIP % ", advskew: 255", "virtualip[0].advskew: 255 is out of range (0..254)"),
]

ROUTING = [
    (
        "gateways: [{name: GW, interface: wan, gateway: 2001:db8::1}]",
        "gateways[0].gateway: '2001:db8::1' is no inet address",
    ),
    ("gateways: [{name: GW, interface: wan}]", "gateways[0].gateway: is required, interface 'wan'"),
    (
        "gateways: [{name: GW, interface: wan, gateway: 203.0.113.1, latencylow: 600}]",
        "gateways[0].latencyhigh: has to be higher",
    ),
    ("gateway_groups: [{name: G}]", "gateway_groups[0].tier1: at least one tier needs a gateway"),
    (
        "gateways: [{name: GW, interface: wan, gateway: 203.0.113.1}]\n"
        "staticroutes: [{network: 2001:db8:5::/48, gateway: GW}]",
        "staticroutes[0].gateway: 'GW' is an IPv4 gateway",
    ),
]

RULE = "filter: {rules: [{interface: lan, %s}]}"
FIREWALL = [
    (RULE % "destination: {port: 443}", "filter.rules[0].destination.port: ports require protocol"),
    (RULE % "destination: {port: 443}, protocol: TCP/UDP", ""),
    (RULE % "source: '2001:db8::1'", "filter.rules[0].source.network: '2001:db8::1' does not ma"),
    (RULE % "source: [any, lan]", "filter.rules[0].source.network: 'any' cannot be combined"),
    (RULE % "source: {network: [lan, wan], invert: true}", "filter.rules[0].source.invert: only"),
    (RULE % "icmptype: [echoreq]", "filter.rules[0].icmptype: requires protocol ICMP"),
    (RULE % "max_src_conn: 5", "filter.rules[0].max_src_conn: requires protocol TCP"),
    (
        RULE % "protocol: TCP, max_src_conn_rate: 5",
        "filter.rules[0].max_src_conn_rates: has to be set together with max_src_conn_rate",
    ),
    (RULE % "statetype: none, max: 5", "filter.rules[0].max: has no effect without states"),
    (RULE % "received_on: [wan]", "filter.rules[0].received_on: requires direction 'out'"),
    (
        "nat: {outbound_rules: [{interface: wan, target: wanip}]}",
        "nat.outbound_mode: the mode 'automatic' ignores nat.outbound_rules",
    ),
    (
        "nat: {outbound_mode: hybrid, outbound_rules: [{interface: wan, target: any}]}",
        "nat.outbound_rules[0].target: cannot be 'any'",
    ),
    (
        "nat: {port_forwards: [{interface: wan, destination: wanip}]}",
        "nat.port_forwards[0].target: is required",
    ),
    (
        "nat: {port_forwards: [{interface: wan, destination: {network: wanip, port: 80},"
        " target: 192.0.2.5}]}",
        "nat.port_forwards[0].destination.port: ports require protocol",
    ),
    (
        "nat: {one_to_one: [{interface: wan, external: 203.0.113.8/29, source: 192.0.2.5}]}",
        "nat.one_to_one[0].external: needs the same prefix length",
    ),
    (
        "nat: {npt: [{interface: wan, source: 2001:db8:1::/48, destination: 2001:db8:2::/56}]}",
        "nat.npt[0].destination.network: needs the same prefix length",
    ),
    ("nat: {npt: [{source: 2001:db8:1::/48}]}", "nat.npt[0].interface: is required"),
    ("aliases: [{name: tcp, type: host, content: [192.0.2.5]}]", "aliases[0].name: 'tcp' is a res"),
    ("aliases: [{name: w, type: port}]", "aliases[0].content: is required for this type"),
    (
        "aliases: [{name: a1, type: host}, {name: a1, type: network}]",
        "aliases[0].name: An alias with this name already exists",
    ),
    (
        "trafficshaper: {pipes: [{description: P, bandwidth: 5, bandwidth_metric: Gbit}]}",
        "trafficshaper.pipes[0].bandwidth: exceeds the maximum",
    ),
]

DNS = [
    ("unbound: {enabled: true}\ndnsmasq: {enabled: true}", "unbound.port: port 53 is already used"),
    ("unbound: {enabled: true}\ndnsmasq: {enabled: true, port: 0}", ""),
    (
        "unbound: {dots: [{server: 192.0.2.53}, {type: forward, server: 192.0.2.54}]}",
        "unbound.dots[1].type: '.' cannot be forwarded with and without TLS",
    ),
    ("dnsmasq: {hosts: [{host: nas}]}", "dnsmasq.hosts[0].host: needs host and ip"),
    (
        "dnscrypt_proxy: {listen_addresses: ['0.0.0.0:5353', '[::]:5353']}",
        "dnscrypt_proxy.listen_addresses: 0.0.0.0 and [::] exclude",
    ),
    ("bind: {enabled: true}", "bind.rndcsecret: is required"),
    ("bind: {rndcsecret: QUFB, listenv4: any}", ""),
    ("bind: {rndcsecret: QUFB, listenv4: [192.0.2.1, any]}", "bind.listenv4: 'any' cannot be com"),
    ("unbound: {dots: [{server: 10.0.0.0/8}]}", "unbound.dots[0].server: '10.0.0.0/8' is not a va"),
    ("unbound: {dots: [{server: any}]}", "unbound.dots[0].server: 'any' is not a valid IP"),
]
ZONE = (
    "bind: {{rndcsecret: QUFB, domains: [{{domainname: example.com, {0}}}],"
    " records: [{{domain: example.com, name: '@', type: NS, value: {1}}}]}}"
)
DNS += [
    (ZONE.format("serial: 1", "ns.example.net."), ""),
    (ZONE.format("ttl: 60", "ns.example.net."), "bind.domains[0].serial: a number is required"),
    (ZONE.format("serial: ²", "ns.example.net."), "bind.domains[0].serial: a number is required"),
    (ZONE.format("serial: 1", "ns1"), "bind.records[0].value: 'ns1.example.com' has no A or AAAA"),
    (ZONE.format("serial: 1", "192.0.2.1"), "bind.records[0].value: '192.0.2.1' is no host n"),
    (ZONE.format("type: secondary", "ns1"), "bind.domains[0].primaryip: is required"),
    (
        "bind: {rndcsecret: QUFB, domains: [{domainname: example.com, serial: 1}]}",
        "bind.domains[0].domainname: zone 'example.com' has no NS record",
    ),
]

RECORD = (
    "bind: {{rndcsecret: QUFB, domains: [{{domainname: example.com, serial: 1}}], records:"
    " [{{domain: example.com, name: '@', type: NS, value: ns.example.net.}},"
    " {{domain: example.com, name: '{0}', type: {1}, value: '{2}'}}]}}"
)
# compared with named-checkzone and named-checkconf, which apply check-names like named does
DNS += [
    (RECORD.format(name, kind, value), message and f"bind.records[1].{message}")
    for name, kind, value, message in (
        ("www", "A", "192.0.2.5", ""),
        ("*.apps", "A", "192.0.2.5", ""),
        ("www", "A", "os-x", "value: 'os-x' is no address for type A"),
        ("www", "AAAA", "192.0.2.5", "value: '192.0.2.5' is no address for type AAAA"),
        ("192.0.2.1/33", "A", "192.0.2.1", "name: '192.0.2.1/33' is no host name"),
        ("a_b", "A", "192.0.2.1", "name: 'a_b' is no host name"),
        ("a b", "TXT", "x", "name: 'a b' is no valid DNS name"),
        ("a..b", "TXT", "x", "name: 'a..b' is no valid DNS name"),
        ("_acme-challenge", "TXT", "x", ""),
        ("www.example.net.", "A", "192.0.2.1", "name: 'www.example.net' is outside of the zone"),
        ("www", "CNAME", "_x.example.net.", ""),
        ("www", "CNAME", "a b", "value: 'a b' is no valid DNS name"),
        ("0/25", "NS", "ns.example.net.", ""),
        ("sub", "NS", "ns_1.example.net.", "value: 'ns_1.example.net.' is no host name"),
        ("5", "PTR", "www.example.com.", ""),
        ("5", "PTR", "www example", "value: 'www example' is no host name"),
        ("@", "MX", "10 mail.example.net.", ""),
        ("@", "MX", "0 .", ""),
        ("@", "MX", "mail.example.net.", "value: expected a priority and a host name"),
        ("@", "MX", "70000 mail.example.net.", "value: expected a priority and a host name"),
        ("@", "MX", "10 192.0.2.1", "value: '192.0.2.1' is no host name"),
    )
]

KEA = "kea: {dhcp4: {interfaces: [lan], subnets: [{subnet: 192.0.2.0/26, %s}]%s}}"
DHCP = [
    (KEA % ("pools: [192.0.2.10-192.0.2.20]", ""), ""),
    (KEA % ("pools: [192.0.2.50-192.0.2.90]", ""), "kea.dhcp4.subnets[0].pools: '192.0.2.50-192"),
    (
        KEA
        % (
            "",
            ", reservations: [{subnet: 192.0.2.0/26, ip_address: 192.0.2.99, client_id: '01:02'}]",
        ),
        "kea.dhcp4.reservations[0].ip_address: '192.0.2.99' is not part of",
    ),
    (
        KEA % ("", ", options: [{description: o, code: 42, encoding: string, data: x}]"),
        "kea.dhcp4.options[0].encoding: option 42 requires ipv4-address or hex",
    ),
    (
        KEA % ("", ", options: [{description: o, code: 42, encoding: ipv4-address, data: x}]"),
        "kea.dhcp4.options[0].data: 'x' does not fit the encoding 'ipv4-address'",
    ),
    (KEA % ("", ", options: [{description: o, code: 300, data: '00'}]"), "options[0].code: '300'"),
    (
        "dnsmasq: {dhcp_ranges: [{interface: lan, start_addr: 192.0.2.10}]}",
        "dnsmasq.dhcp_ranges[0].end_addr: is required",
    ),
    (
        "dnsmasq: {dhcp_ranges: [{interface: lan, constructor: lan, start_addr: '2001:db8::1'}]}",
        "dnsmasq.dhcp_ranges[0].start_addr: a constructor needs partial",
    ),
    ("dnsmasq: {dhcp_options: [{value: x}]}", "dnsmasq.dhcp_options[0].option: set either"),
    (
        "dnsmasq: {dhcp_options: [{option: 6, value: '2001:db8::1'}]}",
        "dnsmasq.dhcp_options[0].value: '2001:db8::1' is no IPv4 address",
    ),
    (
        "radvd: [{interface: lan, adv_ra_src_address: fe80::1}]",
        "radvd[0].adv_ra_src_address: 'fe80::1' is no virtual IP",
    ),
    (
        "radvd: [{interface: lan, min_rtr_adv_interval: 500}]",
        "radvd[0].min_rtr_adv_interval: cannot be greater than 450",
    ),
]

SERVER = "openvpn: {instances: [{role: server, description: S, %s}]}"
TUNNEL = "server: 198.51.100.0/26"
IPSEC = "ipsec: {connections: [{description: C, version: 1, proposals: [%s]}]}"
VPN = [
    (SERVER % TUNNEL, "openvpn.instances[0].cert: is required for a server"),
    (SERVER % "verify_client_cert: none", "openvpn.instances[0].server: a tunnel network is req"),
    (
        SERVER % f"{TUNNEL}, verify_client_cert: none",
        "openvpn.instances[0].verify_client_cert: requires an authmode, otherwise clients would",
    ),
    (
        SERVER % f"{TUNNEL}, keepalive_interval: 10, keepalive_timeout: 15",
        "openvpn.instances[0].keepalive_timeout: has to be at least twice",
    ),
    (SERVER % f"{TUNNEL}, dev_type: ovpn, proto: tcp", "openvpn.instances[0].proto: dev_type 'ov"),
    ("openvpn: {instances: [{role: client}]}", "openvpn.instances[0].remote: is required for a"),
    (
        "openvpn: {instances: [{role: client, username: u, remote: [vpn.example.com]}]}",
        "openvpn.instances[0].username: username and password belong together",
    ),
    (IPSEC % "aes256-sha256-mlkem768", "ipsec.connections[0].proposals: "),
    (
        "ipsec: {vtis: [{reqid: 1, tunnel_local: 192.0.2.1, tunnel_remote: '2001:db8::1'}]}",
        "ipsec.vtis[0].tunnel_local: needs the same address family as tunnel_remote",
    ),
    (
        "wireguard: {servers: [{name: a, privkey: QUFB, port: 51820},"
        " {name: b, privkey: QUFC, port: 51820}]}",
        "wireguard.servers[0].port: port 51820 is used by two",
    ),
]

MONIT = "monit: {services: [{name: s, type: %s}], tests: [{name: t, action: alert, %s}]}"
SERVICES = [
    (MONIT % ("system, tests: [t]", "condition: loadavg (5min) is greater than 4"), ""),
    (MONIT % ("filesystem", "condition: failed host 192.0.2.1"), "monit.services[0].path: is req"),
    (
        MONIT % ("system, tests: [t]", "condition: space usage is greater than 80%"),
        "monit.services[0].tests: test 't' (SpaceUsage) does not fit service type 'system'",
    ),
    (
        MONIT % ("system", "condition: loadavg (5min) is greater than 4, type: Timestamp"),
        "monit.tests[0].type: the condition is of type 'SystemResource'",
    ),
    (
        "syslog: {destinations: [{hostname: 192.0.2.20, transport: udp6}]}",
        "syslog.destinations[0].transport: does not match '192.0.2.20'",
    ),
    (
        "syslog: {destinations: [{hostname: log.example.com, transport: tls4}]}",
        "syslog.destinations[0].certificate: is required for transport 'tls4'",
    ),
    (
        "netflow: {capture: {interfaces: [lan], egress_only: [wan]}}",
        "netflow.capture.egress_only: 'wan' is not in 'interfaces'",
    ),
]

CASES = [
    *SYSTEM,
    *INTERFACES,
    *WIRELESS,
    *VIRTUAL_IPS,
    *ROUTING,
    *FIREWALL,
    *DNS,
    *DHCP,
    *VPN,
    *SERVICES,
]


@pytest.mark.parametrize(("extra", "message"), CASES, ids=[case[1] or "accepted" for case in CASES])
def test_combination(extra: str, message: str) -> None:
    found = errors(extra)
    if message:
        assert any(message in error for error in found), found
    else:
        assert found == []


HA = """
interfaces: {opt1: {if: vtnet2, ipaddr: 198.51.100.1/30}}
hasync: {pfsyncinterface: opt1, synchronizetoip: 198.51.100.2, username: root, password: x}
"""


@pytest.mark.parametrize(
    ("extra", "message"),
    [
        ("bind: {rndcsecret: QUFB}", "bind: has no effect without os-bind in system.firmware"),
        ("zabbix_agent: {hostname: a}", "without os-zabbix8-agent or os-zabbix74-agent or"),
        (HA, "hasync.pfsyncinterface: no filter rule passes protocol PFSYNC on 'opt1'"),
        (HA, "hasync.synchronizetoip: nothing is synchronised without syncitems"),
        (
            f"{HA}\nsystem: {{webgui: {{interfaces: [lan]}}}}",
            "system.webgui.interfaces: the web interface of the peer has to listen on 'opt1'",
        ),
        (
            "unbound: {dnsbl: [{description: ads, type: [ag]}]}",
            "unbound.dnsbl: the lists are never downloaded without a cron entry for 'unbound dn",
        ),
        (
            "unbound: {enabled: true, dots: [{type: forward, domain: example.com,"
            " server: 192.0.2.5}]}",
            "unbound.dots[0].domain: Unbound answers for the name of the firewall itself",
        ),
        ("unbound: {enabled: true, regdhcp: true}", "unbound.regdhcp: only reads the leases of"),
        (
            "ntpd: {servers: [192.0.2.5]}\nchrony: {enabled: true}",
            "chrony.enabled: ntpd is enabled as well",
        ),
        ("dnscrypt_proxy: {enabled: true}", "dnscrypt_proxy: the first start needs internet"),
        (WLAN % "mode: hostap", "wireless[0].cloneif: no enabled interface uses 'ath0_wlan1'"),
        (
            WLAN % "}, {if: ath0, cloneif: ath0_wlan2, channel: 6",
            "wireless[1].channel: ignored, the entry of 'ath0' with use_common decides",
        ),
        (
            WLAN % "regdomain: fcc, regcountry: DE",
            "wireless[0].regdomain: ignored, regcountry 'DE' selects 'etsi'",
        ),
        (WLAN % "rsn_preauth: true", "wireless[0].rsn_preauth: OPNsense stores this field but"),
        (WLAN % "wpa: {enabled: true, passphrase: 12345678}", "wireless[0].wpa.wpa_mode: 1 is"),
    ],
)
def test_settings_without_effect(extra: str, message: str) -> None:
    found = warnings(extra)
    assert any(message in warning for warning in found), found


def test_clean_configuration_has_no_warnings() -> None:
    assert warnings("") == []


KEY_USAGE, SERVER_AUTH = "0603551d0f", "06082b06010505070301"


@pytest.mark.parametrize(
    ("extensions", "warned"), [(KEY_USAGE + SERVER_AUTH, False), (SERVER_AUTH, True)]
)
def test_openvpn_certificate_without_key_usage(extensions: str, warned: bool) -> None:
    body = base64.b64encode(bytes.fromhex(extensions)).decode()
    pem = f"-----BEGIN CERTIFICATE-----\\n{body}\\n-----END CERTIFICATE-----\\n"
    found = warnings(
        f'certs: {{ca: [{{description: CA, crt: "{pem}"}}],'
        f' cert: [{{description: C, caref: CA, crt: "{pem}"}}]}}\n'
        f"openvpn: {{instances: [{{role: server, description: S, {TUNNEL}, cert: C}}]}}"
    )
    message = "openvpn.instances[0].cert: the certificate needs a key usage"
    assert any(message in warning for warning in found) == warned


@pytest.mark.parametrize(
    ("options", "warned"),
    [
        ("dns_servers: [192.0.2.1]", True),
        ("dns_servers: [192.0.2.1], push_route: [198.51.100.64/26]", True),
        ("dns_servers: [192.0.2.1], push_route: [192.0.2.1/32]", False),
        ("dns_servers: [192.0.2.1], push_route: [192.0.2.1]", False),
        ("dns_servers: [192.0.2.1], redirect_gateway: [def1]", False),
        ("dns_servers: [198.51.100.1]", False),
        ("dns_servers: [9.9.9.9]", False),
    ],
)
def test_openvpn_clients_can_reach_their_dns_server(options: str, warned: bool) -> None:
    pem = '"-----BEGIN CERTIFICATE-----\\nQUFB\\n-----END CERTIFICATE-----\\n"'
    found = warnings(
        f"certs: {{ca: [{{description: CA, crt: {pem}}}],"
        f" cert: [{{description: C, caref: CA, crt: {pem}}}]}}\n"
        f"openvpn: {{instances: [{{role: server, description: S, {TUNNEL}, cert: C, {options}}}]}}"
    )
    message = "openvpn.instances[0].dns_servers: clients get no route to 192.0.2.1"
    assert any(message in warning for warning in found) == warned
