"""The checker has to notice mistakes, otherwise the example tests prove nothing."""

import pytest
from lxml import etree

from .model_check import problems
from .support import generate

RULE = "OPNsense/Firewall/Filter/rules/rule"


@pytest.fixture
def root() -> etree._Element:
    root = generate("""
        categories: [{name: Servers}]
        filter: {rules: [{interface: lan, categories: [Servers]}]}
        nat: {port_forwards: [{interface: wan, destination: wanip, target: 192.0.2.5}]}
        vlans: [{vlanif: vlan0.1.5, if: vtnet1, tag: 5}]
    """)
    assert problems(etree.tostring(root)) == []
    return root


def _set(path: str, text: str):
    def change(root: etree._Element) -> None:
        root.find(path).text = text

    return change


def _drop(path: str):
    def change(root: etree._Element) -> None:
        element = root.find(path)
        element.getparent().remove(element)

    return change


def _add(path: str, tag: str):
    return lambda root: etree.SubElement(root.find(path), tag)


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (_set(f"{RULE}/action", "allow"), "rules.rule.action: 'allow' is not one of"),
        (_set(f"{RULE}/enabled", "yes"), "rules.rule.enabled: 'yes' is no boolean"),
        (_set("vlans/vlan/tag", "x"), "tag: 'x' is no integer"),
        (_set(f"{RULE}/categories", "Servers"), "categories: 'Servers' points nowhere"),
        (_set("vlans/vlan/tag", "5000"), "tag: 5000 is outside of 1..4094"),
        (_set("vlans/vlan/vlanif", ""), "vlanif: required but empty"),
        (_drop(f"{RULE}/quick"), "rules.rule.quick: missing"),
        (_add(RULE, "floating"), "rules.rule.floating: not in the model"),
        (_add("nat/rule/destination", "any"), "DNat.rule.destination.any: not in the model"),
        (_add(".", "aliases"), "/aliases: not known to any model"),
        (lambda root: root.find("vlans").attrib.clear(), "Vlan: version is None"),
        (lambda root: root.find("nat/rule").attrib.clear(), "DNat.rule: no uuid attribute"),
    ],
)
def test_mistake_is_found(root: etree._Element, change, message: str) -> None:
    change(root)
    assert any(message in problem for problem in problems(etree.tostring(root)))
