"""layout.py names model fields as plain text, so typos there have to be caught here."""

import tomllib

import pytest
from lxml import etree

from opnsense_config_generator import fields
from opnsense_config_generator.layout import MOVED, PLUGINS, RULES, SECTIONS
from opnsense_config_generator.reference import FieldSpec, NodeSpec, load_model, reference_version
from opnsense_config_generator.references import HANDLERS
from opnsense_config_generator.schema import (
    Branch,
    Leaf,
    Listing,
    Node,
    adjusted_model,
    yaml_tree,
)
from opnsense_config_generator.version import OPNSENSE_VERSION, TOOL_VERSION

from .model_check import MODELS, ROOT


@pytest.mark.parametrize("model", RULES)
def test_rules_name_existing_fields(model: str) -> None:
    assert model in {section.model for section in SECTIONS}
    for path in RULES[model]:
        node = load_model(model).root
        for part in path.split("."):
            assert isinstance(node, NodeSpec), path
            assert part in node.children, path
            node = node.children[part]


def _leaves(node: Node) -> list[Leaf]:
    if isinstance(node, Leaf):
        return [node]
    branch = node.item if isinstance(node, Listing) else node
    return [leaf for child in branch.children.values() for leaf in _leaves(child)]


def test_every_field_type_is_validated() -> None:
    known = {*fields._CHECKERS, *HANDLERS, "BooleanField", "PresenceField", "JsonField"}
    # any text; the commands are checked by the test bench
    known |= {"PasswordField", "Sha256PasswordField", "ConfigdActionsField"}
    unknown = {leaf.spec.type for leaf in _leaves(yaml_tree())} - known
    # list types whose items are described elsewhere
    assert unknown <= {"Interfaces.Dhcp4RequestOptionsField", "Interfaces.Dhcp6RequestOptionsField"}


def test_defaults_are_valid() -> None:
    """Some models of OPNsense have a default that OPNsense itself refuses."""
    for leaf in _leaves(yaml_tree()):
        if leaf.spec.default and leaf.spec.type not in HANDLERS:
            split = fields.separator(leaf.spec)
            default = leaf.spec.default.split(split) if split else leaf.spec.default
            assert fields.parse(leaf.spec, default) == leaf.spec.default


def test_moved_keys_do_not_exist_any_more() -> None:
    for old in MOVED:
        node: Node | None = yaml_tree()
        for part in old.split("."):
            if isinstance(node, Listing) and part == "*":
                node = node.item
                continue
            branch = node.item if isinstance(node, Listing) else node
            assert isinstance(branch, Branch), old
            node = branch.children.get(part)
            if node is None:
                break
        assert node is None, f"{old} is a valid key"


def test_plugin_sections_exist() -> None:
    assert set(PLUGINS) <= set(yaml_tree().children)


def test_plugin_packages_can_be_installed() -> None:
    """Every section needs its package in system.firmware.plugins."""
    spec = adjusted_model("Core/Firmware").children["plugins"]
    assert isinstance(spec, FieldSpec)
    packages = [name for names in PLUGINS.values() for name in names]
    assert fields.parse(spec, packages) == ",".join(packages)


def test_versions_agree() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
    assert project["version"] == TOOL_VERSION
    assert reference_version() == OPNSENSE_VERSION


# NetworkInterface.xml only exists in memory: fromLegacy() and toLegacy() in
# NetworkInterfaceField.php translate it to what <interfaces> really looks like.
ONLY_IN_MEMORY = {"type4", "type6", "identifier", "dhcp6_request_dns", "pending_action"}
ONLY_IN_CONFIG = {"subnet", "subnetv6", "mediaopt", "dhcp6_norequest_dns"}
SET_BY_OPNSENSE = {"internal_dynamic", "virtual", "type"}


def test_interfaces_have_the_fields_opnsense_knows() -> None:
    model = etree.parse(MODELS / "Interfaces" / "NetworkInterface.xml").getroot()
    items = model.find("items/interface")
    assert items is not None
    known = {str(f.tag) for f in items if isinstance(f.tag, str) and f.get("volatile") != "true"}
    ours = set(load_model("Legacy/Interfaces").root.children["interface"].children)  # type: ignore[union-attr]
    assert ours - ONLY_IN_CONFIG - SET_BY_OPNSENSE == known - ONLY_IN_MEMORY


def test_system_settings_of_the_default_configuration_are_known() -> None:
    config = etree.parse(ROOT / "opnsense_reference" / "default_config.xml").getroot()
    system = config.find("system")
    assert system is not None
    known = set(load_model("Legacy/System").root.children)
    # models of their own; ipv6allow is migrated to Interfaces/Settings
    others = {"group", "user", "firmware", "ipv6allow"}
    assert {str(node.tag) for node in system} - others <= known
