"""Reads OPNsense model definitions (Model.xml) into plain Python objects.

The definitions are the ones OPNsense itself loads (OPNsense/Base/BaseModel.php), so names, types,
defaults and allowed values are never repeated in this code base.
"""

import json
from collections.abc import Iterator, Mapping
from dataclasses import dataclass, field
from functools import cache
from importlib.resources import files
from importlib.resources.abc import Traversable

from lxml import etree

type Option = str | dict[str, Option]

# field classes that are required and bring a default without the model saying so
_CLASS_DEFAULTS = {"IPsec.CharonLogLevelField": "1"}


@dataclass(frozen=True)
class Constraint:
    kind: str
    message: str
    fields: tuple[str, ...] = ()
    check: str = ""
    operator: str = ""
    ignore_case: bool = False


@dataclass(frozen=True)
class FieldSpec:
    """A single value of a model."""

    name: str
    type: str
    module: str
    props: Mapping[str, Option] = field(default_factory=dict)
    constraints: tuple[Constraint, ...] = ()
    volatile: bool = False

    @property
    def required(self) -> bool:
        return self.flag("Required") or self.type in _CLASS_DEFAULTS

    @property
    def default(self) -> str:
        if self.type in ("BooleanField", "PresenceField"):
            return self.text("Default") or "0"
        return self.text("Default") or _CLASS_DEFAULTS.get(self.type, "")

    @property
    def options(self) -> dict[str, str]:
        """Allowed values of an OptionField, option groups flattened."""
        result: dict[str, str] = {}
        values = self.props.get("OptionValues", {})
        assert isinstance(values, dict)
        for key, label in values.items():
            if isinstance(label, dict):
                result.update({sub: str(text) for sub, text in label.items()})
            else:
                result[key] = label
        return result

    def text(self, prop: str) -> str:
        value = self.props.get(prop, "")
        return value.strip() if isinstance(value, str) else ""

    def flag(self, prop: str, default: bool = False) -> bool:
        return self.text(prop).upper() == "Y" if prop in self.props else default


@dataclass(frozen=True)
class NodeSpec:
    """A container or, when is_list is set, one item of a repeated element (ArrayField)."""

    name: str
    children: dict[str, "FieldSpec | NodeSpec"]
    is_list: bool = False
    is_keyed: bool = False  # items are named by the interface instead of <name>
    volatile: bool = False


@dataclass(frozen=True)
class ModelSpec:
    name: str
    mount: str
    version: str
    description: str
    root: NodeSpec

    @property
    def is_legacy_list(self) -> bool:
        """'+' mounts hold bare repeated elements without a versioned parent."""
        return self.mount.endswith("+")

    @property
    def is_legacy_page(self) -> bool:
        """Read by PHP code that tests for the presence of an element instead of its value."""
        return self.name.startswith("Legacy/")

    @property
    def path(self) -> tuple[str, ...]:
        """Elements below <opnsense> that lead to the model root."""
        parts = tuple(part for part in self.mount.rstrip("+").split("/") if part)
        return parts[:-1] if self.is_legacy_list else parts


def _parse_option(element: etree._Element) -> Option:
    if len(element) == 0:
        return element.text or ""
    children = (child for child in element if isinstance(child.tag, str))
    return {str(child.get("value", child.tag)): _parse_option(child) for child in children}


def _parse_constraints(element: etree._Element) -> Iterator[Constraint]:
    for item in element:
        if not isinstance(item.tag, str) or item.find("type") is None:
            continue  # <reference> only repeats a constraint declared on another field
        fields = [node.text or "" for node in item.findall("addFields/*")]
        if (other := item.findtext("field")) is not None:
            fields.append(other)
        yield Constraint(
            kind=item.findtext("type") or "",
            message=(item.findtext("ValidationMessage") or "").strip(),
            fields=tuple(fields),
            check=item.findtext("check") or "",
            operator=item.findtext("operator") or "",
            ignore_case=item.findtext("caseInsensitive") == "Y",
        )


# BaseModel.php calls the PHP method set<tag>(), whose name is case insensitive
_SPELLING = {"Type": "type", "Filters": "filters", "NetmaskAllowed": "NetMaskAllowed"}


def _parse_node(element: etree._Element, module: str) -> dict[str, FieldSpec | NodeSpec]:
    result: dict[str, FieldSpec | NodeSpec] = {}
    for child in element:
        if not isinstance(child.tag, str):
            continue
        name, kind = str(child.tag), child.get("type")
        # custom ArrayField classes (".\VlanField") are recognised by having typed children
        has_fields = any(sub.get("type") for sub in child if isinstance(sub.tag, str))
        if kind is None or kind == "ArrayField" or has_fields:
            children = _parse_node(child, module)
            result[name] = NodeSpec(
                name,
                children,
                is_list=kind not in (None, "ContainerField"),
                is_keyed=kind == "KeyedField",
                volatile=child.get("volatile") == "true",
            )
            continue
        constraints = child.find("Constraints")
        result[name] = FieldSpec(
            name=name,
            type=kind.replace(".\\", f"{module}."),
            module=module,
            props={
                _SPELLING.get(str(prop.tag), str(prop.tag)): _parse_option(prop)
                for prop in child
                if isinstance(prop.tag, str) and prop.tag != "Constraints"
            },
            constraints=tuple(_parse_constraints(constraints)) if constraints is not None else (),
            volatile=child.get("volatile") == "true",
        )
    return result


def parse_model(name: str, source: bytes) -> ModelSpec:
    root = etree.fromstring(source)
    items = root.find("items")
    assert items is not None, name
    return ModelSpec(
        name=name,
        mount=(root.findtext("mount") or "").strip(),
        version=(root.findtext("version") or "").strip(),
        description=" ".join((root.findtext("description") or "").split()),
        root=NodeSpec("", _parse_node(items, name.partition("/")[0])),
    )


def _reference() -> Traversable:
    return files("opnsense_reference")


@cache
def load_model(name: str) -> ModelSpec:
    """Load '<Module>/<Model>'; module 'Legacy' holds the pages OPNsense has no model for."""
    if name.startswith("Legacy/"):
        path = files("opnsense_config_generator") / "legacy_models" / f"{name[7:]}.xml"
    else:
        path = _reference() / "mvc_models" / f"{name}.xml"
    return parse_model(name, path.read_bytes())


@cache
def _options() -> dict[str, object]:
    data: dict[str, object] = json.loads((_reference() / "options.json").read_text())
    return data


def option_list(name: str) -> tuple[str, ...]:
    values = _options()[name]
    assert isinstance(values, list)
    return tuple(values)


def option_map(name: str) -> dict[str, tuple[str, ...]]:
    values = _options()[name]
    assert isinstance(values, dict)
    return {key: tuple(items) for key, items in values.items()}


@cache
def port_names() -> dict[str, int]:
    values = _options()["port_names"]
    assert isinstance(values, dict)
    return dict(values)


@cache
def wireless_countries() -> dict[str, str]:
    """Country code -> regulatory domain."""
    values = _options()["wireless_countries"]
    assert isinstance(values, dict)
    return dict(values)


def reference_version() -> str:
    return (_reference() / "VERSION").read_text().strip()
