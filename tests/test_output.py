"""Values that the generator adds or converts, because OPNsense needs them in config.xml."""

import pytest
from lxml import etree

from .support import generate


def _text(root: etree._Element, path: str) -> str | None:
    return root.findtext(path)


def test_unused_sections_are_not_written() -> None:
    root = generate()
    assert root.tag == "opnsense"
    written = {child.tag for child in root} | {child.tag for child in root.find("OPNsense")}
    assert not written & {"virtualip", "hasync", "openvpn", "unboundplus", "bind", "Kea"}


def test_every_model_section_has_the_version_of_the_reference() -> None:
    root = generate("vlans: [{if: vtnet1, tag: 5, vlanif: vlan0.5}]\nunbound: {enabled: true}")
    assert root.find("vlans").get("version")
    assert root.find("OPNsense/unboundplus").get("version")


def test_virtual_ip() -> None:
    root = generate(
        "virtualip: [{interface: lan, mode: carp, address: 192.0.2.60/26, vhid: 7, password: x,"
        " advskew: 100, peer: 192.0.2.2}]"
    )
    vip = root.find("virtualip/vip")
    values = {child.tag: child.text for child in vip if child.text}
    assert (
        values.items()
        >= {
            "interface": "lan",
            "mode": "carp",
            "subnet": "192.0.2.60",
            "subnet_bits": "26",
            "vhid": "7",
            "advbase": "1",
            "advskew": "100",
            "peer": "192.0.2.2",
        }.items()
    )
    assert vip.get("uuid")


def test_high_availability() -> None:
    root = generate(
        "hasync: {pfsyncinterface: lan, pfsyncversion: 1500, synchronizetoip: 192.0.2.2,"
        " username: root, password: x, syncitems: [aliases, rules]}"
    )
    hasync = root.find("hasync")
    assert _text(hasync, "pfsyncversion") == "1500"
    assert _text(hasync, "syncitems") == "aliases,rules"


def test_rules_keep_their_order() -> None:
    root = generate(
        "filter: {rules: [{interface: lan, description: a}, {interface: lan, description: b},"
        " {interface: lan, description: c, sequence: 500}, {interface: lan, description: d}]}"
    )
    rules = root.iterfind("OPNsense/Firewall/Filter/rules/rule")
    assert [rule.findtext("sequence") for rule in rules] == ["100", "200", "500", "600"]


def test_port_forward_opens_the_firewall_by_itself() -> None:
    root = generate(
        "nat: {port_forwards: [{interface: wan, protocol: tcp, target: 192.0.2.5,"
        " local_port: 443, destination: {network: wanip, port: 443}, pass: rule}]}"
    )
    rule = root.find("nat/rule")
    assert _text(rule, "pass") == "rule"
    assert _text(rule, "destination/network") == "wanip"
    assert _text(rule, "disabled") == "0"


def test_outbound_nat_mode_and_rules_live_apart() -> None:
    root = generate(
        "nat: {outbound_mode: hybrid, outbound_rules: [{interface: wan, target: 203.0.113.3}]}"
    )
    assert _text(root, "nat/outbound/mode") == "hybrid"
    assert _text(root, "OPNsense/Firewall/Filter/snatrules/rule/target") == "203.0.113.3"


@pytest.mark.parametrize(
    ("extra", "expected"),
    [
        ("", " ".join(f"{number}.opnsense.pool.ntp.org" for number in range(4))),
        ("ntpd: {servers: [192.0.2.5, {address: 192.0.2.6, prefer: true}]}", "192.0.2.5 192.0.2.6"),
        ("ntpd: {servers: []}", None),
        ("chrony: {enabled: true}", None),
    ],
)
def test_time_servers(extra: str, expected: str | None) -> None:
    root = generate(extra)
    assert _text(root, "system/timeservers") == expected
    if "prefer" in extra:
        assert _text(root, "ntpd/prefer") == "192.0.2.6"


def test_name_servers_and_their_gateways() -> None:
    root = generate(
        "system: {dns_servers: [192.0.2.53, {address: 203.0.113.9, gateway: GW}]}\n"
        "gateways: [{name: GW, interface: wan, gateway: 203.0.113.1}]"
    )
    assert [server.text for server in root.iterfind("system/dnsserver")] == [
        "192.0.2.53",
        "203.0.113.9",
    ]
    assert _text(root, "system/dns1gw") is None
    assert _text(root, "system/dns2gw") == "GW"


def test_prefix_delegation_is_requested() -> None:
    root = generate(
        "interfaces: {wan: {ipaddrv6: dhcp6}, lan: {ipaddrv6: track6, track6_interface: wan}}"
    )
    assert _text(root, "interfaces/wan/dhcp6-ia-pd-len") == "0"
    assert _text(root, "interfaces/lan/track6-prefix-id") == "0"


ACME = (
    "acme_client: {enabled: true, accounts: [{name: a, email: admin@example.com}],"
    " validations: [{name: v, method: http01}],"
    " certificates: [{name: www.example.com, account: a, validation_method: v}]}\n"
)


@pytest.mark.parametrize(
    "cron", ["", "cron: [{command: acmeclient cron-auto-renew, description: x, hours: '3'}]"]
)
def test_certificates_are_renewed(cron: str) -> None:
    root = generate(ACME + cron)
    (job,) = root.iterfind("OPNsense/cron/jobs/job")
    assert job.findtext("command") == "acmeclient cron-auto-renew"
    assert job.findtext("origin") == "AcmeClient"
    assert _text(root, "OPNsense/AcmeClient/settings/UpdateCron") == job.get("uuid")
    assert job.findtext("hours") == ("3" if cron else "0")


def test_presence_flags_are_left_out_when_false() -> None:
    """Legacy PHP code only looks whether these elements exist."""
    root = generate("system: {disableconsolemenu: false, webgui: {noantilockout: true}}")
    assert root.find("system/disableconsolemenu") is None
    assert root.find("system/webgui/noantilockout") is not None


def test_names_are_not_interpreted() -> None:
    root = generate("aliases: [{name: a1, type: host, content: ['192.0.2.5'], description: '<&>'}]")
    assert _text(root, "OPNsense/Firewall/Alias/aliases/alias/description") == "<&>"
