"""Where OPNsense models appear in the YAML file and how their fields are named there.

The default is mechanical: a field keeps its OPNsense name in snake_case, 'descr' becomes
'description', 'enable' becomes 'enabled', a 'general' level disappears and a container that only
holds one list becomes that list. RULES lists the exceptions.
"""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Section:
    key: str  # path in the YAML file
    model: str  # '<Module>/<Model>' in opnsense_reference/mvc_models or legacy_models
    path: str = ""  # part of the model shown at this key


@dataclass(frozen=True)
class Rule:
    """Differences between a model field and its YAML counterpart."""

    key: str | None = ""  # new name, dots nest; '.' merges a container into its parent; None hides
    required: bool = False
    default: str | None = None  # replaces the model default
    type: str = ""  # replaces the field type, see fields.py
    invert: bool = False  # 'disabled' in OPNsense, 'enabled' in YAML


HIDDEN = Rule(key=None)
MERGED = Rule(key=".")

# The order is also the order of the sections in config.xml.
SECTIONS = (
    Section("system", "Legacy/Root"),
    Section("tunables", "Core/Tunables"),
    Section("system", "Legacy/System"),
    Section("system.firmware", "Core/Firmware"),
    Section("system.groups", "Auth/Group"),
    Section("system.users", "Auth/User"),
    Section("system.authservers", "Legacy/AuthServer"),
    Section("git_backup", "Backup/GitSettings"),
    Section("nextcloud_backup", "Backup/NextcloudSettings"),
    Section("sftp_backup", "Backup/SftpSettings"),
    Section("certs.ca", "Trust/Ca"),
    Section("certs.cert", "Trust/Cert"),
    Section("certs.crl", "Legacy/Crl"),
    Section("certs.settings", "Trust/General"),
    Section("interfaces", "Legacy/Interfaces"),
    Section("interface_groups", "Firewall/Group"),
    Section("interface_settings", "Interfaces/Settings"),
    Section("vlans", "Interfaces/Vlan"),
    Section("laggs", "Interfaces/Lagg"),
    Section("bridges", "Interfaces/Bridge"),
    Section("ppps", "Legacy/Ppps"),
    Section("gifs", "Interfaces/Gif"),
    Section("gres", "Interfaces/Gre"),
    Section("vxlans", "Interfaces/VxLan"),
    Section("loopbacks", "Interfaces/Loopback"),
    Section("taps", "Interfaces/Tap"),
    Section("wireless", "Interfaces/Wlan"),
    Section("neighbors", "Interfaces/Neighbor"),
    Section("virtualip", "Interfaces/Vip"),
    Section("hasync", "Core/Hasync"),
    Section("gateways", "Routing/Gateways"),
    Section("gateway_groups", "Routing/GatewayGroups"),
    Section("staticroutes", "Routes/Route"),
    Section("categories", "Firewall/Category"),
    Section("aliases", "Firewall/Alias", "aliases"),
    Section("geoip", "Firewall/Alias", "geoip"),
    Section("schedules", "Legacy/Schedules"),
    Section("nat", "Legacy/OutboundNat"),
    Section("filter.rules", "Firewall/Filter", "rules"),
    Section("nat.outbound_rules", "Firewall/Filter", "snatrules"),
    Section("nat.one_to_one", "Firewall/Filter", "onetoone"),
    Section("nat.npt", "Firewall/Filter", "npt"),
    Section("nat.port_forwards", "Firewall/DNat"),
    Section("trafficshaper", "TrafficShaper/TrafficShaper"),
    Section("unbound", "Unbound/Unbound"),
    Section("dnsmasq", "Dnsmasq/Dnsmasq"),
    Section("kea.dhcp4", "Kea/KeaDhcpv4"),
    Section("kea.dhcp6", "Kea/KeaDhcpv6"),
    Section("kea.ddns", "Kea/KeaDdns"),
    Section("kea.ctrl_agent", "Kea/KeaCtrlAgent"),
    Section("dhcrelay", "DHCRelay/DHCRelay"),
    Section("radvd", "Radvd/Radvd"),
    Section("ntpd", "Legacy/Ntpd"),
    Section("openvpn", "OpenVPN/OpenVPN"),
    Section("ipsec", "Legacy/IPsecEnable"),
    Section("ipsec", "IPsec/IPsec"),
    Section("ipsec", "IPsec/Swanctl"),
    Section("wireguard", "Wireguard/General"),
    Section("wireguard.servers", "Wireguard/Server"),
    Section("wireguard.clients", "Wireguard/Client"),
    Section("syslog", "Syslog/Syslog"),
    Section("syslog", "Legacy/Syslog"),
    Section("cron", "Cron/Cron"),
    Section("monit", "Monit/Monit"),
    Section("netflow", "Diagnostics/Netflow"),
    Section("system_health", "Diagnostics/SystemHealth"),
    Section("hostwatch", "Hostdiscovery/Hostwatch"),
    # plugins
    Section("qemu_guest_agent", "QemuGuestAgent/QemuGuestAgent"),
    Section("zabbix_agent", "ZabbixAgent/ZabbixAgent"),
    Section("chrony", "Chrony/General"),
    Section("bind", "Bind/General"),
    Section("bind.acls", "Bind/Acl"),
    Section("bind.domains", "Bind/Domain"),
    Section("bind.records", "Bind/Record"),
    Section("bind.dnsbl", "Bind/Dnsbl"),
    Section("dnscrypt_proxy", "Dnscryptproxy/General"),
    Section("dnscrypt_proxy.servers", "Dnscryptproxy/Server"),
    Section("dnscrypt_proxy.forwards", "Dnscryptproxy/Forward"),
    Section("dnscrypt_proxy.cloaks", "Dnscryptproxy/Cloak"),
    Section("dnscrypt_proxy.whitelists", "Dnscryptproxy/Whitelist"),
    Section("dnscrypt_proxy.dnsbl", "Dnscryptproxy/Dnsbl"),
    Section("acme_client", "AcmeClient/AcmeClient"),
    Section("haproxy", "HAProxy/HAProxy"),
    Section("caddy", "Caddy/Caddy"),
    Section("nginx", "Nginx/Nginx"),
    Section("squid", "Proxy/Proxy"),
    Section("c_icap", "CICAP/General"),
    Section("c_icap.antivirus", "CICAP/Antivirus"),
    Section("relayd", "Relayd/Relayd"),
    Section("stunnel", "Stunnel/Stunnel"),
    Section("frr", "Quagga/General"),
    Section("frr.bgp", "Quagga/BGP"),
    Section("frr.ospf", "Quagga/OSPF"),
    Section("frr.ospf6", "Quagga/OSPF6"),
    Section("frr.rip", "Quagga/RIP"),
    Section("frr.bfd", "Quagga/BFD"),
    Section("frr.static", "Quagga/STATICd"),
    Section("upnp", "Legacy/Miniupnpd"),
    Section("mdns_repeater", "MDNSRepeater/MDNSRepeater"),
    Section("igmp_proxy", "Legacy/IgmpProxy"),
    Section("tayga", "Tayga/General"),
    Section("tayga.static_mappings", "Tayga/StaticMapping"),
    Section("isc_dhcp.dhcp4", "Legacy/Dhcpd"),
    Section("isc_dhcp.dhcp6", "Legacy/Dhcpdv6"),
    Section("tailscale", "Tailscale/Settings"),
    Section("tailscale.authentication", "Tailscale/Authentication"),
    Section("zerotier", "Zerotier/Zerotier"),
    Section("netbird", "Netbird/Settings"),
    Section("netbird.authentication", "Netbird/Authentication"),
    Section("tinc", "Tinc/Tinc"),
    Section("openconnect", "Openconnect/General"),
    Section("cloudflared", "Cloudflared/Cloudflared"),
    Section("ddclient", "DynDNS/DynDNS"),
    Section("rfc2136", "Legacy/Rfc2136"),
    Section("freeradius", "Freeradius/General"),
    Section("freeradius.users", "Freeradius/User"),
    Section("freeradius.clients", "Freeradius/Client"),
    Section("freeradius.eap", "Freeradius/Eap"),
    Section("freeradius.ldap", "Freeradius/Ldap"),
    Section("freeradius.ldap_groups", "Freeradius/Ldapgroup"),
    Section("freeradius.avpairs", "Freeradius/Avpair"),
    Section("freeradius.proxy", "Freeradius/Proxy"),
    Section("freeradius.dhcp", "Freeradius/Dhcp"),
    Section("freeradius.leases", "Freeradius/Lease"),
    Section("crowdsec", "CrowdSec/General"),
    Section("clamav", "ClamAV/General"),
    Section("clamav.urls", "ClamAV/Url"),
    Section("maltrail", "Maltrail/General"),
    Section("maltrail.server", "Maltrail/Server"),
    Section("maltrail.sensor", "Maltrail/Sensor"),
    Section("wazuh_agent", "WazuhAgent/WazuhAgent"),
    Section("tor", "Tor/General"),
    Section("tor.relay", "Tor/Relay"),
    Section("tor.exit_policies", "Tor/ACLExitPolicy"),
    Section("tor.socks_policies", "Tor/ACLSocksPolicy"),
    Section("tor.hidden_services", "Tor/HiddenService"),
    Section("tor.hidden_service_acls", "Tor/HiddenServiceACL"),
    Section("telegraf", "Telegraf/General"),
    Section("telegraf.input", "Telegraf/Input"),
    Section("telegraf.output", "Telegraf/Output"),
    Section("telegraf.keys", "Telegraf/Key"),
    Section("node_exporter", "NodeExporter/General"),
    Section("net_snmp", "Netsnmp/General"),
    Section("net_snmp.users", "Netsnmp/User"),
    Section("netdata", "Netdata/General"),
    Section("ntopng", "Ntopng/General"),
    Section("lldpd", "Lldpd/General"),
    Section("zabbix_proxy", "Zabbixproxy/General"),
    Section("postfix", "Postfix/General"),
    Section("postfix.antispam", "Postfix/Antispam"),
    Section("postfix.domains", "Postfix/Domain"),
    Section("postfix.recipients", "Postfix/Recipient"),
    Section("postfix.recipient_bccs", "Postfix/Recipientbcc"),
    Section("postfix.senders", "Postfix/Sender"),
    Section("postfix.sender_bccs", "Postfix/Senderbcc"),
    Section("postfix.sender_canonicals", "Postfix/Sendercanonical"),
    Section("postfix.header_checks", "Postfix/Headerchecks"),
    Section("postfix.addresses", "Postfix/Address"),
    Section("rspamd", "Rspamd/RSpamd"),
    Section("nut", "Nut/Nut"),
    Section("apcupsd", "Apcupsd/Apcupsd"),
    Section("redis", "Redis/Redis"),
)

# Written even when the YAML file does not mention them. The boot process relies on their values.
ALWAYS = frozenset(
    {
        "Legacy/Root",
        "Legacy/System",
        "Legacy/OutboundNat",
        "Interfaces/Settings",
        "Auth/Group",
        "Auth/User",
        "Diagnostics/SystemHealth",
        "Firewall/Filter",
    }
)

# YAML section -> packages that provide it, any one of them is enough
PLUGINS: dict[str, tuple[str, ...]] = {
    "git_backup": ("os-git-backup",),
    "qemu_guest_agent": ("os-qemu-guest-agent",),
    "zabbix_agent": (
        "os-zabbix8-agent",
        "os-zabbix74-agent",
        "os-zabbix7-agent",
        "os-zabbix6-agent",
    ),
    "chrony": ("os-chrony",),
    "bind": ("os-bind",),
    "dnscrypt_proxy": ("os-dnscrypt-proxy",),
    "acme_client": ("os-acme-client",),
    "haproxy": ("os-haproxy",),
    "caddy": ("os-caddy",),
    "nginx": ("os-nginx",),
    "squid": ("os-squid",),
    "c_icap": ("os-c-icap",),
    "relayd": ("os-relayd",),
    "stunnel": ("os-stunnel",),
    "frr": ("os-frr",),
    "upnp": ("os-upnp",),
    "mdns_repeater": ("os-mdns-repeater",),
    "igmp_proxy": ("os-igmp-proxy",),
    "tayga": ("os-tayga",),
    "isc_dhcp": ("os-isc-dhcp",),
    "tailscale": ("os-tailscale",),
    "zerotier": ("os-zerotier",),
    "netbird": ("os-netbird",),
    "tinc": ("os-tinc",),
    "openconnect": ("os-openconnect",),
    "cloudflared": ("os-cloudflared",),
    "ddclient": ("os-ddclient",),
    "rfc2136": ("os-rfc2136",),
    "freeradius": ("os-freeradius",),
    "crowdsec": ("os-crowdsec",),
    "clamav": ("os-clamav",),
    "maltrail": ("os-maltrail",),
    "wazuh_agent": ("os-wazuh-agent",),
    "tor": ("os-tor",),
    "telegraf": ("os-telegraf",),
    "node_exporter": ("os-node_exporter",),
    "net_snmp": ("os-net-snmp",),
    "netdata": ("os-netdata",),
    "ntopng": ("os-ntopng",),
    "lldpd": ("os-lldpd",),
    "zabbix_proxy": (
        "os-zabbix8-proxy",
        "os-zabbix74-proxy",
        "os-zabbix7-proxy",
        "os-zabbix6-proxy",
    ),
    "postfix": ("os-postfix",),
    "rspamd": ("os-rspamd",),
    "nut": ("os-nut",),
    "apcupsd": ("os-apcupsd",),
    "nextcloud_backup": ("os-nextcloud-backup",),
    "sftp_backup": ("os-sftp-backup",),
    "redis": ("os-redis",),
}


def _endpoints(rules: str, *names: str) -> dict[str, Rule]:
    """source_net, source_not, ... of the firewall models as 'source: {network, port, invert}'."""
    keys = {"net": "network", "port": "port", "not": "invert"}
    return {
        f"{rules}.rule.{side}_{name}": Rule(f"{side}.{keys[name]}")
        for side in ("source", "destination")
        for name in names
    }


RULES: dict[str, dict[str, Rule]] = {
    "Legacy/Root": {"filter": MERGED},
    "Legacy/System": {
        "dnsserver": HIDDEN,
        **{f"dns{number}gw": HIDDEN for number in range(1, 9)},
        "timeservers": HIDDEN,
        "disableconsolemenu": Rule(default="1"),
        "usevirtualterminal": Rule(default="1"),
        "dnsallowoverride": Rule(default="1"),
        "pf_share_forward": Rule(default="1"),
        "lb_use_sticky": Rule(default="1"),
        "disablenatreflection": Rule(default="1"),
        "ssh.noauto": Rule(key=None, default="1"),
    },
    "Auth/User": {
        "user.disabled": Rule("enabled", invert=True),
        "user.password": Rule(type="PasswordField"),
        "user.authorizedkeys": Rule("authorized_keys"),
        "user.scope": HIDDEN,
        "user.pwd_changed_at": HIDDEN,
        "user.dashboard": HIDDEN,
        "user.menu_favorites": HIDDEN,
    },
    "Auth/Group": {"group.scope": HIDDEN, "group.member": Rule("members")},
    "Legacy/AuthServer": {
        "authserver.caseInSensitiveUsernames": Rule("case_insensitive_usernames"),
    },
    # the model default 'alert' is no valid choice
    "Firewall/Alias": {"aliases.alias.type": Rule(required=True, default="")},
    "Core/Firmware": {"plugins": Rule(type="PluginListField")},
    "Core/Tunables": {
        "item.tunable": Rule(required=True),
        "item.value": Rule(required=True),
    },
    "Trust/Ca": {
        "ca.crt": Rule(type="PemField", required=True),
        "ca.prv": Rule(type="PemField"),
    },
    "Trust/Cert": {
        "cert.crt": Rule(type="PemField", required=True),
        "cert.csr": Rule(type="PemField"),
        "cert.prv": Rule(type="PemField"),
    },
    "Trust/General": {
        "CipherString": Rule("cipher_string"),
        "MinProtocol_DTLS": Rule("min_protocol_dtls"),
    },
    "Legacy/Interfaces": {
        "interface.internal_dynamic": HIDDEN,
        "interface.virtual": HIDDEN,
        "interface.type": HIDDEN,
        "interface.dhcp6_norequest_dns": Rule("dhcp6_request_dns", default="0", invert=True),
    },
    "Interfaces/Vip": {
        "vip.subnet": Rule("address", required=True),
        "vip.subnet_bits": Rule("prefix"),
        "vip.gateway": Rule(type="AddressField"),
    },
    # the device name is needed to assign the device, so it is never chosen behind the user's back
    "Interfaces/Loopback": {"loopback.deviceId": Rule("device_id", required=True)},
    "Interfaces/VxLan": {"vxlan.deviceId": Rule("device_id", required=True)},
    "Interfaces/Tap": {"tap.deviceId": Rule("device_id", required=True)},
    "Interfaces/Wlan": {
        "clone.cloneif": Rule(required=True),
        "clone.wep.keys": Rule(type="WepKeyField"),
    },
    "Interfaces/Gif": {
        "gif.if": Rule("local_interface", type="LinkInterfaceField"),
        "gif.ipaddr": Rule("local_address", type="AddressField"),
        "gif.remote-addr": Rule(required=True),
    },
    "Interfaces/Gre": {
        "gre.if": Rule("local_interface", type="LinkInterfaceField"),
        "gre.ipaddr": Rule("local_address", type="AddressField"),
        "gre.remote-addr": Rule(required=True),
    },
    "Routing/Gateways": {"gateway_item.disabled": Rule("enabled", invert=True)},
    "Routing/GatewayGroups": {
        "gateway_group.item": Rule("tier1"),
        **{f"gateway_group.item{tier}": Rule(f"tier{tier}") for tier in range(2, 6)},
    },
    "Firewall/Filter": {
        **_endpoints("rules", "net", "port", "not"),
        **_endpoints("snatrules", "net", "port", "not"),
        **_endpoints("npt", "net"),
        **_endpoints("onetoone", "net", "not"),
        # OPNsense preselects these; a wrong guess would open or translate the wrong side
        "npt.rule.interface": Rule(required=True, default=""),
        "onetoone.rule.interface": Rule(required=True, default=""),
    },
    "Firewall/DNat": {
        "rule.disabled": Rule("enabled", invert=True),
        "rule.interface": Rule(required=True),
        "rule.source.not": Rule("invert"),
        "rule.destination.network": Rule(required=True),
        "rule.destination.not": Rule("invert"),
        "rule.category": Rule("categories"),
        "rule.associated-rule-id": HIDDEN,
    },
    "Legacy/OutboundNat": {"mode": Rule("outbound_mode")},
    "TrafficShaper/TrafficShaper": {
        "pipes.pipe.number": Rule(type="ShaperNumberField"),
        "queues.queue.number": Rule(type="ShaperNumberField"),
        "rules.rule.sequence": Rule(type="SequenceField", default=""),
        "pipes.pipe.origin": Rule(key=None, default="TrafficShaper"),
        "queues.queue.origin": Rule(key=None, default="TrafficShaper"),
        "rules.rule.origin": Rule(key=None, default="TrafficShaper"),
        "rules.rule.interface": Rule(required=True, default=""),
    },
    "Unbound/Unbound": {
        "acls": MERGED,
        "acls.default_action": Rule("acl_default_action"),
        "acls.acl": Rule("acls"),
        "forwarding": MERGED,
        "forwarding.enabled": Rule("forwarding"),
        "dots.dot.server": Rule(type="AddressField"),
    },
    "Kea/KeaDhcpv4": {
        "subnets.subnet4.option": Rule("options"),
        "reservations.reservation.option": Rule("options"),
    },
    "Kea/KeaDhcpv6": {
        "pd_pools.pd_pool.prefix": Rule(type="AddressField"),
        "subnets.subnet6.option": Rule("options"),
        "reservations.reservation.option": Rule("options"),
    },
    "Legacy/Ntpd": {name: HIDDEN for name in ("prefer", "iburst", "noselect", "ispool")},
    "Legacy/IPsecEnable": {"enable": Rule("enabled")},
    "IPsec/IPsec": {
        "general.enabled": HIDDEN,
        "charon.plugins.attr.dns": Rule(type="AddressField"),
        "charon.plugins.attr.nbns": Rule(type="AddressField"),
    },
    "Wireguard/Server": {"servers.server.gateway": Rule(type="AddressField")},
    "IPsec/Swanctl": {"VTIs": Rule("vtis"), "SPDs": Rule("spds")},
    "Cron/Cron": {"jobs.job.origin": HIDDEN},
    "Monit/Monit": {
        "alert": Rule("alerts"),
        "service": Rule("services"),
        "test": Rule("tests"),
    },
    "Diagnostics/Netflow": {"collect": MERGED, "collect.enable": Rule("collect")},
    "QemuGuestAgent/QemuGuestAgent": {"general.DisabledRPCs": Rule("disabled_rpcs")},
    "ZabbixAgent/ZabbixAgent": {
        "local": MERGED,
        "settings": MERGED,
        "settings.main": MERGED,
        "settings.tuning": MERGED,
        "settings.features": MERGED,
        "settings.main.listenIP": Rule("listen_ip"),
        "settings.main.sourceIP": Rule("source_ip"),
        "settings.features.encryptionidentity": Rule("encryption_identity"),
        "settings.features.encryptionpsk": Rule("encryption_psk"),
        "userparameters.userparameter.id": HIDDEN,
        "aliases.alias.id": HIDDEN,
    },
    # the model default is no valid choice, the form shows the first one
    "Syslog/Syslog": {"destinations.destination.transport": Rule(default="udp4")},
    "Bind/General": {
        # the model default is a key that everybody knows
        "rndcsecret": Rule(required=True, default=""),
        "forwarders": Rule(type="AddressField"),
    },
    "Bind/Domain": {
        "domains.domain.primaryip": Rule(type="AddressField"),
        "domains.domain.forwardserver": Rule(type="AddressField"),
    },
    "AcmeClient/AcmeClient": {
        "settings": MERGED,
        "settings.TLSchallengePort": Rule("tls_challenge_port"),
        "settings.UpdateCron": HIDDEN,
        "settings.haproxyIntegration": HIDDEN,
        "settings.haproxyAclRef": HIDDEN,
        "settings.haproxyActionRef": HIDDEN,
        "settings.haproxyServerRef": HIDDEN,
        "settings.haproxyBackendRef": HIDDEN,
        "settings.showIntro": Rule(key=None, default="0"),
        "accounts.account.id": HIDDEN,
        "accounts.account.statusCode": HIDDEN,
        "accounts.account.statusLastUpdate": HIDDEN,
        "certificates.certificate.id": HIDDEN,
        "certificates.certificate.certRefId": HIDDEN,
        "certificates.certificate.lastUpdate": HIDDEN,
        "certificates.certificate.statusCode": HIDDEN,
        "certificates.certificate.statusLastUpdate": HIDDEN,
        "validations.validation.id": HIDDEN,
        "validations.validation.http_haproxyInject": HIDDEN,
        "validations.validation.http_haproxyFrontends": HIDDEN,
        "actions.action.id": HIDDEN,
    },
    "HAProxy/HAProxy": {
        "frontends.frontend.ssl_clientAuthCAs": Rule("ssl_client_auth_cas"),
        "frontends.frontend.ssl_clientAuthCRLs": Rule("ssl_client_auth_crls"),
        "errorfiles.errorfile.code": Rule(default="x503"),  # the model default is no valid choice
        "general.storeOcsp": HIDDEN,  # replaced by tuning.ocspUpdateEnabled
        "general.showIntro": Rule(key=None, default="0"),
        **{
            f"{items}.id": HIDDEN
            for items in (
                "frontends.frontend",
                "backends.backend",
                "servers.server",
                "acls.acl",
                "luas.lua",
                "fcgis.fcgi",
                "errorfiles.errorfile",
                "mapfiles.mapfile",
                "groups.group",
                "users.user",
                "cpus.cpu",
                "resolvers.resolver",
                "mailers.mailer",
            )
        },
        # superseded fields that only the migrations of the plugin still read
        **{
            f"healthchecks.healthcheck.{name}": HIDDEN
            for name in ("force_ssl", "agentPort", "dbUser", "smtpDomain")
        },
        **{f"acls.acl.{name}": HIDDEN for name in ("value", "urlparam", "queryBackend")},
        **{
            f"actions.action.{name}": HIDDEN
            for name in (
                *(
                    f"http_request_{old}"
                    for old in (
                        "auth",
                        "deny_status",
                        "redirect",
                        "lua",
                        "use_service",
                        "add_header_name",
                        "add_header_content",
                        "set_header_name",
                        "set_header_content",
                        "del_header_name",
                        "replace_header_name",
                        "replace_header_regex",
                        "replace_value_name",
                        "replace_value_regex",
                        "set_path",
                        "set_var_scope",
                        "set_var_name",
                        "set_var_expr",
                    )
                ),
                *(
                    f"http_response_{old}"
                    for old in (
                        "lua",
                        "add_header_name",
                        "add_header_content",
                        "set_header_name",
                        "set_header_content",
                        "del_header_name",
                        "replace_header_name",
                        "replace_header_regex",
                        "replace_value_name",
                        "replace_value_regex",
                        "set_status_code",
                        "set_status_reason",
                        "set_var_scope",
                        "set_var_name",
                        "set_var_expr",
                    )
                ),
                "tcp_request_content_lua",
                "tcp_request_content_use_service",
                "tcp_request_inspect_delay",
                "tcp_response_content_lua",
                "tcp_response_inspect_delay",
            )
        },
        "maintenance": MERGED,
        "maintenance.cronjobs.syncCertsCron": HIDDEN,
        "maintenance.cronjobs.updateOcsp": HIDDEN,  # its configd action no longer exists
        "maintenance.cronjobs.updateOcspCron": HIDDEN,
        "maintenance.cronjobs.reloadServiceCron": HIDDEN,
        "maintenance.cronjobs.restartServiceCron": HIDDEN,
    },
    "Proxy/Proxy": {
        "general.alternateDNSservers": Rule("alternate_dns_servers"),
        "forward.addACLforInterfaceSubnets": Rule("add_acl_for_interface_subnets"),
        "forward.acl.remoteACLs": Rule("remote_acls"),
        "error_pages": MERGED,
        "error_pages.template": Rule("error_pages_template"),
        "forward.acl.remoteACLs.UpdateCron": HIDDEN,
        # the first choice of the form; only used by matches of type date_range and weekday_range
        **{
            f"pac.match.{name}_{side}": Rule(default=default)
            for name, default in (("date", "JAN"), ("weekday", "MON"))
            for side in ("from", "to")
        },
    },
    "Nginx/Nginx": {
        "ip_acl.data": Rule("entries"),
        "ip_acl_item": HIDDEN,
        "sni_hostname_upstream_map.data": Rule("entries"),
        "sni_hostname_upstream_map_item": HIDDEN,
        "ban": HIDDEN,  # filled by the running service
        "syslog_target.nohostname": Rule(default="0"),
        "http_server.verify_client": Rule(default="off"),  # the model has "Off", which it refuses
        "stream_server.verify_client": Rule(default="off"),
    },
    "Caddy/Caddy": {
        "reverseproxy.basicauth.basicauthpass": Rule(type="PasswordField"),
    },
    "CICAP/General": {"listenaddress": Rule(type="AddressField")},
    "Quagga/OSPF": {"interfaces.interface.transmitdelay": HIDDEN},  # never written to frr.conf
    "Quagga/OSPF6": {"interfaces.interface.transmitdelay": HIDDEN},
    "Quagga/BFD": {"neighbors.neighbor.address": Rule(type="AddressField")},
    "Tayga/General": {
        name: Rule(type="AddressField")
        for name in ("v4address", "v4destination", "v6address", "v6destination")
    },
    "Zerotier/Zerotier": {"apiAccessToken": HIDDEN},  # nothing reads it
    # the model default is no valid choice, the form shows the first one
    "Tinc/Tinc": {"networks.network.debuglevel": Rule(default="d0")},
    "DynDNS/DynDNS": {"accounts.account.checkip": Rule(required=True, default="")},
    "Openconnect/General": {
        name: Rule(required=True, default="") for name in ("server", "user", "password")
    },
    "ClamAV/General": {"disablecache": HIDDEN},  # nothing reads it
    "NodeExporter/General": {"interrupts": HIDDEN},  # nothing reads it
    "Freeradius/General": {"dhcplistenip": Rule(type="AddressField")},
    "Freeradius/Client": {"clients.client.ip": Rule(required=True)},
    "Freeradius/Dhcp": {
        "dhcps.dhcp.netmask": Rule(type="AddressField"),
        "dhcps.dhcp.gatewayip": Rule(type="AddressField"),
    },
    "Freeradius/Proxy": {
        "homeservers.homeserver.type": Rule(default="auth"),  # the first choice of the form
        "homeservers.homeserver.ipaddr": Rule(default=""),  # the model has a typo, 172.0.0.1
        "homeservers.homeserver.ipaddr6": Rule(default=""),
        "homeservers.homeserver.virtualserver": Rule(default=""),
    },
    "Freeradius/Lease": {"leases.lease.ip": Rule(type="AddressField")},
    "Maltrail/General": {"adminpassword": Rule(type="Sha256PasswordField")},
    "Tor/General": {
        "control_port_password_hashed": HIDDEN,
        "logfilelevel": Rule(default="notice"),  # the model default is no valid choice
        "sysloglevel": Rule(default="notice"),
        "client_authentications.client_auth.onion_service": Rule(required=True, default=""),
        "client_authentications.client_auth.auth_cookie": Rule(required=True, default=""),
    },
    "Netsnmp/General": {"listen": Rule(type="AddressField")},
    "Zabbixproxy/General": {
        "listenip": Rule(type="AddressField"),
        "sourceip": Rule(type="AddressField"),
    },
    "Postfix/General": {
        "bind_address": Rule(type="AddressField"),
        "bind_address6": Rule(type="AddressField"),
    },
    "Legacy/Miniupnpd": {"permuser": Rule("acl"), "num_permuser": HIDDEN},
}

# Lists that OPNsense keeps apart and joins by UUID; in YAML the entries stand where they belong.
EMBEDDED: Mapping[tuple[str, str], str] = {
    ("Nginx/Nginx", "ip_acl.data"): "ip_acl_item",
    ("Nginx/Nginx", "sni_hostname_upstream_map.data"): "sni_hostname_upstream_map_item",
}


def _endpoint(raw: object) -> object:
    """'source: lan', 'source: [lan, 192.0.2.0/24]' and 'source: {any: true}'."""
    if isinstance(raw, str | list):
        return {"network": raw}
    if isinstance(raw, dict) and "any" in raw:
        rest = {key: value for key, value in raw.items() if key != "any"}
        if str(raw["any"]).lower() not in ("true", "yes", "on", "1"):
            return rest
        if "network" in rest:
            raise ValueError("'any' and 'network' exclude each other")
        return {**rest, "network": "any"}
    return raw


def _address_item(raw: object) -> object:
    return {"address": raw} if isinstance(raw, str) else raw


def _split_prefix(*pairs: tuple[str, str]) -> Callable[[object], object]:
    """Accept 192.0.2.1/24 where OPNsense keeps address and prefix length apart."""

    def split(raw: object) -> object:
        if not isinstance(raw, dict):
            return raw
        result: dict[Any, Any] = dict(raw)
        for address, prefix in pairs:
            value = result.get(address)
            if isinstance(value, str) and "/" in value:
                if result.get(prefix) is not None:
                    raise ValueError(f"'{address}' already contains the prefix length")
                result[address], _, result[prefix] = value.partition("/")
        return result

    return split


def _bridge(raw: object) -> object:
    if isinstance(raw, dict) and str(raw.get("stp")).lower() in ("true", "false"):
        raise ValueError("'stp' lists interfaces, use 'enablestp: true' and 'proto: stp'")
    return raw


# YAML path -> function applied to the raw value before validation
SHORTHANDS: Mapping[str, Callable[[object], object]] = {
    "system.dns_servers": _address_item,
    "ntpd.servers": _address_item,
    "bridges": _bridge,
    "virtualip": _split_prefix(("address", "prefix")),
    "interfaces": _split_prefix(("ipaddr", "subnet"), ("ipaddrv6", "subnetv6")),
    **{
        f"{rules}.{side}": _endpoint
        for rules in (
            "filter.rules",
            "nat.outbound_rules",
            "nat.port_forwards",
            "nat.one_to_one",
            "nat.npt",
        )
        for side in ("source", "destination")
    },
}

# Keys of the 1.x format -> what to do instead. '*' stands for any list item or interface.
MOVED: Mapping[str, str] = {
    **{
        f"{key}.{key}": f"list the entries directly under '{key}:'"
        for key in ("interfaces", "vlans", "laggs", "bridges", "gateways", "aliases")
    },
    "staticroutes.routes": "list the entries directly under 'staticroutes:'",
    "cron.jobs": "list the entries directly under 'cron:'",
    "radvd.entries": "list the entries directly under 'radvd:'",
    **{
        f"{key}.general": f"put these keys directly under '{key}:'"
        for key in ("syslog", "monit", "bind", "chrony", "kea.dhcp4", "kea.dhcp6")
    },
    "acme_client.settings": "put these keys directly under 'acme_client:'",
    "acme_client.update_cron": "set automatically, see 'auto_renewal'",
    "system.dnsserver": "renamed to 'dns_servers', a list",
    **{f"system.dns{n}gw": "use 'gateway' in the entries of 'dns_servers'" for n in range(1, 9)},
    "system.timeservers": "use 'ntpd.servers'",
    "system.ipv6allow": "use 'interface_settings.disableipv6'",
    "system.rrdbackup": "no longer exists in OPNsense",
    "system.netflowbackup": "no longer exists in OPNsense",
    "system.webgui.loginautocomplete": "no longer exists in OPNsense",
    "system.ssh.group": "not read by OPNsense, SSH logins need membership of a 'page-all' group",
    "system.users.*.groupname": "use 'system.groups[].members'",
    "system.users.*.scope": "set automatically",
    "system.groups.*.scope": "set automatically",
    "gateways.default_gw_switch_default": "use 'system.gw_switch_default'",
    "interfaces.*.if_name": "renamed to 'if'",
    "interfaces.*.disableipv6": "use 'interface_settings.disableipv6'",
    "interfaces.*.vlanif": "define the VLAN in 'vlans' and use its name in 'if'",
    "interfaces.*.wireless": "use the 'wireless' section",
    "interfaces.*.disablevlanoffloading": "renamed to 'disablevlanhwfilter'",
    "vlans.*.if_name": "renamed to 'if'",
    "laggs.*.laggport": "use 'members'",
    "bridges.*.rstp": "use 'enablestp: true' and 'proto: rstp'",
    "gateways.*.disabled": "use 'enabled: false'",
    "gateways.*.alert_interval": "no longer exists in OPNsense",
    "staticroutes.*.disabled": "use 'enabled: false'",
    **{
        f"{rules}.*.{side}.address": "use 'network'"
        for rules in ("filter.rules", "nat.outbound_rules", "nat.port_forwards", "nat.one_to_one")
        for side in ("source", "destination")
    },
    "filter.rules.*.type": "renamed to 'action'",
    "filter.rules.*.disabled": "use 'enabled: false'",
    "filter.rules.*.floating": "a rule without 'interface' or with several ones is floating",
    "filter.rules.*.os": "no longer exists in OPNsense",
    "filter.rules.*.reply_to": "renamed to 'replyto'",
    "filter.rules.*.associated_rule_id": "use 'pass' in 'nat.port_forwards'",
    "filter.rules.*.tracker": "OPNsense identifies rules by UUID, see 'uuid'",
    "nat.outbound_rules.*.disabled": "use 'enabled: false'",
    "nat.outbound_rules.*.targetip": "renamed to 'target', an address or network",
    "nat.outbound_rules.*.targetip_subnet": "write 'target' as a network",
    "nat.outbound_rules.*.sourceport": "use 'source.port'",
    "nat.outbound_rules.*.dstport": "use 'destination.port'",
    "nat.outbound_rules.*.natport": "renamed to 'target_port'",
    "nat.outbound_rules.*.category": "renamed to 'categories'",
    "nat.port_forwards.*.disabled": "use 'enabled: false'",
    "nat.port_forwards.*.associated_rule_id": "use 'pass: rule' or 'pass: pass'",
    "nat.port_forwards.*.pass_rule": "use 'pass: rule' or 'pass: pass'",
    "nat.port_forwards.*.category": "renamed to 'categories'",
    "nat.one_to_one.*.disabled": "use 'enabled: false'",
    "nat.one_to_one.*.target": "renamed to 'external'",
    **{
        f"nat.one_to_one.*.{side}.port": "a 1:1 translation covers all ports"
        for side in ("source", "destination")
    },
    "unbound.domainoverrides": "use 'unbound.dots' with 'type: forward'",
    "unbound.forward_servers": "use 'unbound.dots' with 'type: forward'",
    "unbound.forward_tls_upstream": "use 'unbound.dots' with 'type: dot'",
    "unbound.custom_options": "no longer exists in OPNsense",
    "unbound.safesearch": "use 'safesearch_providers'",
    "unbound.hosts.*.host": "renamed to 'hostname'",
    "unbound.hosts.*.ip": "renamed to 'server'",
    "unbound.hosts.*.alias": "use 'unbound.aliases'",
    "unbound.hosts.*.aliases": "use 'unbound.aliases'",
    "unbound.cache_max_ttl": "renamed to 'advanced.cachemaxttl'",
    "unbound.cache_min_ttl": "renamed to 'advanced.cacheminttl'",
    "unbound.jostle_timeout": "renamed to 'advanced.jostletimeout'",
    "unbound.loglocal": "renamed to 'advanced.loglocalactions'",
    **{
        f"unbound.{key}": f"renamed to 'advanced.{key.replace('_', '')}'"
        for key in ("hide_identity", "hide_version", "log_queries", "prefetch_key")
    },
    "dnsmasq.hosts.*.mac": "renamed to 'hwaddr'",
    "dnsmasq.dhcp_options.*.number": "renamed to 'option', or 'option6' for DHCPv6",
    "trafficshaper.pipes.*.origin": "set automatically",
    "trafficshaper.queues.*.origin": "set automatically",
    "trafficshaper.rules.*.origin": "set automatically",
    "trafficshaper.rules.*.target_pipe": "use 'target'",
    "trafficshaper.rules.*.target_queue": "use 'target'",
    "acme_client.validations.*.dns_credentials": "use the keys of the chosen 'dns_service'",
    "acme_client.actions.*.extra_params": "use the keys of the chosen 'type'",
    "wireguard.servers.*.description": "use 'name'",
    "wireguard.clients.*.description": "use 'name'",
}
