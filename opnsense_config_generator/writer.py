"""Writes a validated document as config.xml."""

import os

from lxml import etree

from .document import Document, Item
from .fields import separator
from .layout import ALWAYS, SECTIONS
from .reference import FieldSpec, ModelSpec, NodeSpec, load_model
from .version import OPNSENSE_VERSION, TOOL_VERSION


def to_xml(document: Document) -> bytes:
    root = etree.Element("opnsense")
    for name in dict.fromkeys(section.model for section in SECTIONS):
        if name in document.used or name in ALWAYS or document[name].lists:
            _write_model(root, load_model(name), document[name])
    revision = etree.SubElement(root, "revision")
    _text(revision, "username", "(root)")
    _text(revision, "description", f"opnsense-config-generator {TOOL_VERSION} {OPNSENSE_VERSION}")
    _text(revision, "time", os.environ.get("SOURCE_DATE_EPOCH", "0"))
    etree.indent(root, "  ")
    return etree.tostring(root, encoding="utf-8", xml_declaration=True, pretty_print=True)


def _write_model(root: etree._Element, model: ModelSpec, item: Item) -> None:
    parent = root
    for part in model.path:
        found = parent.find(part)
        parent = etree.SubElement(parent, part) if found is None else found
    # The version keeps OPNsense from running the migrations of older configurations.
    if model.version and not model.is_legacy_list:
        parent.set("version", model.version)
    _write_children(parent, item.spec, item, "", model.is_legacy_page)


def _write_children(
    parent: etree._Element, spec: NodeSpec, item: Item, prefix: str, legacy: bool
) -> None:
    """MVC models are written completely, like the web interface does.

    A missing element means 'default' to a model but 'off' to legacy code, where on the other hand
    an empty element can mean 'on'. Legacy pages therefore only get the values that are set.
    """
    for name, child in spec.children.items():
        path = f"{prefix}{name}"
        if child.volatile:
            continue
        if isinstance(child, FieldSpec):
            _write_field(parent, child, item[path], legacy)
        elif child.is_list:
            for entry in item.items(path):
                element = etree.SubElement(parent, entry.key if child.is_keyed else name)
                if not legacy:
                    element.set("uuid", entry.key)
                _write_children(element, child, entry, "", legacy)
        elif not all(field.volatile for field in child.children.values()):
            existing = parent.find(name)
            element = etree.SubElement(parent, name) if existing is None else existing
            _write_children(element, child, item, f"{path}.", legacy)
            if legacy and len(element) == 0:
                parent.remove(element)


def _write_field(parent: etree._Element, spec: FieldSpec, value: str, legacy: bool) -> None:
    if spec.type == "PresenceField":
        value = spec.text("Text") if value == "1" else ""
    elif spec.type == "BooleanField" and legacy and value == "0":
        value = ""
    if spec.flag("Numbered"):
        for number, part in enumerate(filter(None, value.split("\n")), 1):
            _text(parent, f"{spec.name}{number}", part)
    elif value or not legacy:
        for part in value.split(separator(spec)) if spec.flag("Repeat") else [value]:
            _text(parent, spec.name, part)


def _text(parent: etree._Element, tag: str, value: str) -> None:
    etree.SubElement(parent, tag).text = value or None
