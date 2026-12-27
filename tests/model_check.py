"""Compares a config.xml with the OPNsense models, without using any code of the generator.

The model files are read from scratch here on purpose: a misunderstanding in reference.py would
otherwise confirm itself.
"""

import re
from collections.abc import Iterator
from pathlib import Path

from lxml import etree

ROOT = Path(__file__).resolve().parent.parent
MODELS = ROOT / "opnsense_reference" / "mvc_models"

# <opnsense> children that OPNsense reads without a model
LEGACY = {
    "/theme",
    "/system",
    "/crl",
    "/interfaces",
    "/ppps",
    "/schedules",
    "/filter",
    "/nat/outbound",
    "/ntpd",
    "/ipsec",
    "/syslog",
    "/revision",
    # plugins that still have pages without a model
    "/dhcpd",
    "/dhcpdv6",
    "/dnsupdates",
    "/igmpproxy",
    "/installedpackages/miniupnpd",
}


def load_models() -> dict[str, etree._Element]:
    """'<Module>/<Model>' -> root element, without the models that OPNsense never stores."""
    models = {}
    for path in sorted(MODELS.rglob("*.xml")):
        root = etree.parse(path).getroot()
        if (root.findtext("mount") or "").strip() != ":memory:":
            models[path.relative_to(MODELS).with_suffix("").as_posix()] = root
    return models


def problems(config: bytes) -> list[str]:
    root = etree.fromstring(config)
    found: list[str] = []
    seen: set[etree._Element] = set()
    models = load_models()
    for name, model in models.items():
        found += _check_model(root, name, model, seen)
    found += _check_relations(root, models)
    found += _check_uuids(root)
    for element in root.iter(etree.Element):
        path = root.getroottree().getpath(element).removeprefix("/opnsense")
        path = re.sub(r"\[\d+\]", "", path)
        covered = element in seen or any(
            path == p or path.startswith(f"{p}/") or p.startswith(f"{path}/") for p in LEGACY
        )
        # containers above a model, like <OPNsense>, only lead to it
        if path and not covered and not any(child in seen for child in element.iter()):
            found.append(f"{path}: not known to any model")
    return found


def _mount(model: etree._Element) -> tuple[list[str], bool]:
    mount = (model.findtext("mount") or "").strip()
    parts = [part for part in mount.rstrip("+").split("/") if part]
    return parts, mount.endswith("+")


def _items(model: etree._Element) -> etree._Element:
    items = model.find("items")
    assert items is not None
    return items


def _check_model(
    root: etree._Element, name: str, model: etree._Element, seen: set[etree._Element]
) -> Iterator[str]:
    parts, repeated = _mount(model)
    if repeated:
        definition = _items(model)[0]
        for element in root.findall("/".join(parts)):
            yield from _check_entry(element, definition, name, seen)
        return
    element = root.find("/".join(parts))
    if element is None:
        return
    version = (model.findtext("version") or "").strip()
    own = [child for child in element if _definition(model, child) is not None]
    if not own and element.get("version") is None:
        return  # only the parent of another model, OPNsense/bind for example
    seen.add(element)
    if element.get("version", "") != version:  # a few models have none
        yield f"{name}: version is {element.get('version')}, expected {version}"
    others = _mounts_below(parts)
    yield from _check_children(element, _items(model), name, seen, others)


def _definition(model: etree._Element, child: etree._Element) -> etree._Element | None:
    return _items(model).find(str(child.tag))


def _mounts_below(parts: list[str]) -> set[str]:
    """Tags inside this mount point that belong to another model."""
    result = set()
    for model in load_models().values():
        other, _ = _mount(model)
        if other[: len(parts)] == parts and len(other) > len(parts):
            result.add(other[len(parts)])
    return result


def _is_field(definition: etree._Element) -> bool:
    has_fields = any(isinstance(c.tag, str) and c.get("type") for c in definition)
    return bool(definition.get("type")) and not has_fields


def _is_list(definition: etree._Element) -> bool:
    return definition.get("type") not in (None, "ContainerField") and not _is_field(definition)


def _check_entry(
    element: etree._Element, definition: etree._Element, where: str, seen: set[etree._Element]
) -> Iterator[str]:
    seen.add(element)
    if not re.fullmatch(r"[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}", element.get("uuid", "")):
        yield f"{where}.{element.tag}: no uuid attribute"
    yield from _check_children(element, definition, f"{where}.{element.tag}", seen, set())


def _check_children(
    element: etree._Element,
    definition: etree._Element,
    where: str,
    seen: set[etree._Element],
    others: set[str],
) -> Iterator[str]:
    known = {str(c.tag): c for c in definition if isinstance(c.tag, str)}
    for child in element:
        tag = str(child.tag)
        if tag not in known:
            if tag not in others:
                yield f"{where}.{tag}: not in the model"
            continue
        spec = known[tag]
        seen.add(child)
        if spec.get("volatile") == "true":
            yield f"{where}.{tag}: volatile, must not be stored"
        elif _is_field(spec):
            yield from _check_value(child, spec, f"{where}.{tag}")
        elif _is_list(spec):
            yield from _check_entry(child, spec, where, seen)
        else:
            yield from _check_children(child, spec, f"{where}.{tag}", seen, set())
    for tag, spec in known.items():
        if _is_field(spec) and spec.get("volatile") != "true" and element.find(tag) is None:
            yield f"{where}.{tag}: missing"
        elif _is_field(spec) and len(element.findall(tag)) > 1:
            yield f"{where}.{tag}: written {len(element.findall(tag))} times"


def _check_value(element: etree._Element, spec: etree._Element, where: str) -> Iterator[str]:
    value, kind = element.text or "", spec.get("type")
    if len(element) or element.attrib:
        yield f"{where}: a field has neither children nor attributes"
    if value == "":
        if (spec.findtext("Required") or "").strip().upper() == "Y":
            yield f"{where}: required but empty"
        return
    if kind == "BooleanField" and value not in ("0", "1"):
        yield f"{where}: '{value}' is no boolean"
    if kind == "OptionField":
        allowed = _options(spec)
        multiple = (spec.findtext("Multiple") or "").strip().upper() == "Y"
        for part in value.split(",") if multiple else [value]:
            if part not in allowed:
                yield f"{where}: '{part}' is not one of {sorted(allowed)}"
    if kind in ("IntegerField", "AutoNumberField"):
        if not re.fullmatch(r"-?[0-9]+", value):
            yield f"{where}: '{value}' is no integer"
            return
        low, high = spec.findtext("MinimumValue"), spec.findtext("MaximumValue")
        if (low and int(value) < int(low)) or (high and int(value) > int(high)):
            yield f"{where}: {value} is outside of {low}..{high}"


def _options(spec: etree._Element) -> set[str]:
    result = set()
    for option in spec.findall("OptionValues/*"):
        leaves = [option] if len(option) == 0 else list(option)
        result |= {leaf.get("value", str(leaf.tag)) for leaf in leaves}
    return result


def _check_relations(root: etree._Element, models: dict[str, etree._Element]) -> Iterator[str]:
    """Values of ModelRelationField have to be UUIDs of entries of the related model."""
    by_name = {name.lower(): model for name, model in models.items()}  # PHP ignores the case
    for name, model in models.items():
        for field in model.iter(etree.Element):
            if field.get("type") != "ModelRelationField":
                continue
            targets: set[str] = set()
            for relation in field.findall("Model/*"):
                source = (relation.findtext("source") or "").strip().removeprefix("OPNsense.")
                related = by_name.get(source.replace(".", "/").lower())
                if related is None:
                    continue  # model of a plugin that is not supported
                parts, _ = _mount(related)
                path = "/".join(parts)
                items = (relation.findtext("items") or "").replace(".", "/")
                if _mount(related)[1]:
                    entries = root.findall(path)
                else:
                    entries = root.findall(f"{path}/{items}")
                targets |= {entry.get("uuid", "") for entry in entries}
            for element in _elements(root, model, field):
                for uuid in (element.text or "").split(","):
                    if uuid and uuid not in targets:
                        yield f"{name}.{field.tag}: '{uuid}' points nowhere"


def _elements(
    root: etree._Element, model: etree._Element, field: etree._Element
) -> list[etree._Element]:
    path = [str(field.tag)]
    parent = field.getparent()
    while parent is not None and parent.tag != "items":
        path.insert(0, str(parent.tag))
        parent = parent.getparent()
    parts, repeated = _mount(model)
    return root.findall("/".join((parts[:-1] if repeated else parts) + path))


def _check_uuids(root: etree._Element) -> Iterator[str]:
    seen = set()
    for element in root.iter(etree.Element):
        uuid = element.get("uuid")
        if uuid in seen and uuid is not None:
            yield f"{element.tag}: uuid {uuid} is used twice"
        seen.add(uuid)
