"""Names in YAML become whatever the field stores: a UUID, a refid, a gid or the name."""

from collections.abc import Iterator
from typing import Any

import pytest

from opnsense_config_generator.document import Item
from opnsense_config_generator.layout import SECTIONS
from opnsense_config_generator.reference import FieldSpec, NodeSpec
from opnsense_config_generator.references import _labels
from opnsense_config_generator.schema import Leaf, Listing, Node, adjusted_model, yaml_tree

from .support import errors, generate

RULE = "OPNsense/Firewall/Filter/rules/rule"
CERTS = """
certs:
  ca: [{description: CA, crt: "-----BEGIN CERTIFICATE-----\\nAAAA\\n-----END CERTIFICATE-----"}]
  cert:
    - description: Web
      caref: CA
      crt: "-----BEGIN CERTIFICATE-----\\nAAAA\\n-----END CERTIFICATE-----"
"""


def test_relations_become_uuids() -> None:
    root = generate("""
        categories: [{name: One}, {name: Two}]
        filter: {rules: [{interface: lan, categories: [Two, One]}]}
    """)
    known = {
        node.findtext("name"): node.get("uuid")
        for node in root.findall("OPNsense/Firewall/Category/categories/category")
    }
    assert root.findtext(f"{RULE}/categories") == f"{known['Two']},{known['One']}"


def test_certificates_become_refids() -> None:
    root = generate("system: {webgui: {ssl_certref: Web}}" + CERTS)
    refid = root.findtext("cert/refid")
    assert refid and len(refid) == 13
    assert root.findtext("system/webgui/ssl-certref") == refid
    assert root.findtext("cert/caref") == root.findtext("ca/refid")


def test_uuids_only_depend_on_the_name() -> None:
    def uuids(rules: str) -> dict[str | None, str | None]:
        root = generate(f"filter: {{rules: [{rules}]}}")
        return {node.findtext("description"): node.get("uuid") for node in root.findall(RULE)}

    one, two = "{interface: lan, description: One}", "{interface: lan, description: Two}"
    before, after = uuids(one), uuids(f"{two}, {one}")
    assert before["One"] == after["One"]
    assert len(set(after.values())) == 2


def test_own_uuid_wins() -> None:
    uuid = "11111111-2222-4333-8444-555555555555"
    root = generate(f"filter: {{rules: [{{interface: lan, uuid: {uuid}}}]}}")
    assert root.find(RULE).get("uuid") == uuid


def test_automatic_gateways_can_be_referenced() -> None:
    extra = "interfaces: {opt1: {if: vtnet2, description: BACKUP, ipaddr: dhcp}}"
    rule = "filter: {rules: [{interface: lan, gateway: BACKUP_DHCP}]}"
    assert errors(f"{extra}\n{rule}") == []


def test_vpn_groups_exist_while_the_service_is_enabled() -> None:
    rule = "filter: {rules: [{interface: wireguard}]}"
    assert errors(rule) == [
        "filter.rules[0].interface: 'wireguard' only exists while the corresponding VPN service "
        "is enabled"
    ]
    assert errors(f"{rule}\nwireguard: {{enabled: true}}") == []


@pytest.mark.parametrize(
    ("extra", "message"),
    [
        ("filter: {rules: [{interface: dmz}]}", "rules[0].interface: unknown interface 'dmz'"),
        (
            "filter: {rules: [{interface: lan, source: severs}]}\n"
            "aliases: [{name: servers, type: host, content: [192.0.2.5]}]",
            "source.network: 'severs' is no address, network, interface or alias; did you mean 's",
        ),
        ("filter: {rules: [{interface: lan, source: self}]}", "write '(self)'"),
        (
            "filter: {rules: [{interface: lan, source: web}]}\n"
            "aliases: [{name: web, type: port, content: [443]}]",
            "'web' is a port alias, expected addresses",
        ),
        (
            "filter: {rules: [{interface: lan, protocol: TCP, destination: {port: hosts}}]}\n"
            "aliases: [{name: hosts, type: host, content: [192.0.2.5]}]",
            "alias 'hosts' does not contain ports",
        ),
        ("filter: {rules: [{interface: lan, gateway: 203.0.113.1}]}", "use the name of an entry"),
        ("filter: {rules: [{interface: lan, gateway: WAN_GW}]}", "unknown gateway 'WAN_GW'"),
        ("filter: {rules: [{interface: lan, sched: Night}]}", "unknown schedule 'Night'"),
        ("filter: {rules: [{interface: lan, categories: [X]}]}", "unknown categories 'X'"),
        ("staticroutes: [{network: 198.51.100.0/24, gateway: X}]", "unknown gateway 'X'"),
        ("system: {webgui: {ssl_certref: Web}}", "unknown certificate 'Web'; none are defined"),
        ("interfaces: {opt1: {if: lagg3}}", "device 'lagg3' is not defined"),
        ("vlans: [{if: lagg0, tag: 5, vlanif: vlan0.1.5}]", "device 'lagg0' is not defined"),
        (
            "openvpn: {instances: [{role: server, carp_depend_on: 192.0.2.60}]}",
            "no virtual IP of type carp with address or description '192.0.2.60'",
        ),
        (
            "categories: [{name: A}, {name: B}]\nfilter: {rules: [{categories: [C]}]}",
            "unknown categories 'C'; expected one of: A, B",
        ),
        ("aliases: [{name: a1, type: geoip, content: [DEU]}]", "unknown country code 'DEU'"),
        ("aliases: [{name: a1, type: host, content: [192.0.2.0/24]}]", "not valid in an alias of"),
        ("aliases: [{name: a1, type: port, content: [web]}]", "'web' is not valid in an alias"),
        ("system: {webgui: {authmode: [Radius]}}", "unknown authentication server 'Radius'"),
    ],
)
def test_dangling_references(extra: str, message: str) -> None:
    assert any(message in error for error in errors(extra)), errors(extra)


def test_ambiguous_names_need_the_uuid() -> None:
    first = "11111111-2222-4333-8444-555555555555"
    shaper = f"""
        trafficshaper:
          pipes:
            - {{description: Slow, bandwidth: 1, uuid: {first}}}
            - {{description: Slow, bandwidth: 2}}
          rules: [{{interface: wan, target: %s}}]
    """
    assert any("several entries are called 'Slow'" in error for error in errors(shaper % "Slow"))
    root = generate(shaper % first)
    assert root.findtext("OPNsense/TrafficShaper/rules/rule/target") == first


def _relations(node: Node) -> Iterator[dict[str, Any]]:
    if isinstance(node, Leaf):
        models = node.spec.props.get("Model", {})
        assert isinstance(models, dict)
        yield from (relation for relation in models.values() if isinstance(relation, dict))
    else:
        branch = node.item if isinstance(node, Listing) else node
        for child in branch.children.values():
            yield from _relations(child)


def test_every_relation_can_be_resolved() -> None:
    """The model a relation points to exists, and its entries have a name to refer to."""
    known = {section.model.lower(): section.model for section in SECTIONS}
    for relation in _relations(yaml_tree()):
        name = relation["source"].removeprefix("OPNsense.").replace(".", "/").lower()
        node: NodeSpec | FieldSpec = adjusted_model(known[name])
        for part in relation["items"].split("."):
            assert isinstance(node, NodeSpec)
            node = node.children[part]
        assert isinstance(node, NodeSpec)
        main = relation["display"].split(",")[0]
        label, short = _labels(relation, Item(node, ("section",), values={main: "name"}))
        assert "name" in label or short == "name", relation
