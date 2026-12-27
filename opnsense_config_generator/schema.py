"""Builds the Pydantic models of the YAML file from the OPNsense model definitions."""

import dataclasses
import difflib
import functools
import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Annotated, Any, ClassVar, Self

from pydantic import (
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    StringConstraints,
    ValidationError,
    create_model,
    model_validator,
)

from . import fields
from .document import Document, Item
from .errors import ConfigError, Issue, Location
from .layout import EMBEDDED, MOVED, RULES, SECTIONS, SHORTHANDS, Rule
from .reference import FieldSpec, NodeSpec, load_model

# Types that get a value from prepare.py when the user does not choose one
AUTOMATIC = {
    "AutoNumberField",
    "UniqueIdField",
    "Auth.UidField",
    "Auth.GidField",
    "Firewall.FilterSequenceField",
    "Firewall.DNatSequenceField",
    "OpenVPN.VPNIdField",
    "SequenceField",
    "ShaperNumberField",
}
REQUIRED_SECTIONS = {"system", "interfaces"}
_INTERFACE_NAME = r"^(wan|lan|opt[1-9][0-9]*)$"
_SYNONYMS = {"descr": "description", "enable": "enabled"}


@dataclass(frozen=True)
class Leaf:
    spec: FieldSpec
    model: str
    path: str  # below the model root or the enclosing list item
    invert: bool = False

    @property
    def required(self) -> bool:
        return self.spec.required and not self.spec.default and self.spec.type not in AUTOMATIC


@dataclass(frozen=True)
class Listing:
    """A list of mappings, or a mapping of mappings when the items are keyed."""

    item: "Branch"
    spec: NodeSpec
    model: str
    path: str
    required: bool = False


@dataclass
class Branch:
    children: dict[str, "Leaf | Listing | Branch"] = field(default_factory=dict)
    shorthand: Callable[[object], object] | None = None


type Node = Leaf | Listing | Branch


def snake_case(name: str) -> str:
    words = re.sub(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])", "_", name)
    return words.replace("-", "_").lower()


def _fold(key: str) -> str:
    """Spelling differences that never matter: case, '-' and '_'."""
    folded = re.sub(r"[-_]", "", key).lower()
    return _SYNONYMS.get(folded, folded)


def _put(parent: Branch, key: str, node: Node) -> None:
    head, _, rest = key.partition(".")
    if rest:
        child = parent.children.setdefault(head, Branch())
        assert isinstance(child, Branch), f"{key} is not a container"
        _put(child, rest, node)
        return
    existing = parent.children.get(head)
    if isinstance(existing, Branch) and isinstance(node, Branch):
        for name, child in node.children.items():
            _put(existing, name, child)
        return
    assert existing is None, f"key {key} is used twice"
    parent.children[head] = node


def _default_key(spec: FieldSpec | NodeSpec) -> str:
    if spec.name == "general" and isinstance(spec, NodeSpec) and not spec.is_list:
        return "."
    name = snake_case(spec.name)
    return _SYNONYMS.get(name, name)


def _hidden(spec: FieldSpec | NodeSpec) -> bool:
    if isinstance(spec, NodeSpec):
        return False
    return spec.volatile or spec.type == "JsonAuditField"


def _apply(spec: FieldSpec, rule: Rule) -> FieldSpec:
    props = dict(spec.props)
    if rule.default is not None:
        props["Default"] = rule.default
    if rule.required:
        props["Required"] = "Y"
    return dataclasses.replace(spec, type=rule.type or spec.type, props=props)


def adjusted_model(model: str) -> NodeSpec:
    """The model with the types, defaults and requirements of layout.RULES applied."""
    return _adjust(load_model(model).root, RULES.get(model, {}), "")


def _adjust(spec: NodeSpec, rules: Mapping[str, Rule], prefix: str) -> NodeSpec:
    children: dict[str, FieldSpec | NodeSpec] = {}
    for name, child in spec.children.items():
        path = f"{prefix}{name}"
        if isinstance(child, NodeSpec):
            children[name] = _adjust(child, rules, f"{path}.")
        else:
            children[name] = _apply(child, rules.get(path, Rule()))
    return dataclasses.replace(spec, children=children)


def _branch(spec: NodeSpec, model: str, full: str, relative: str) -> Branch:
    """'full' is the path below the model root, 'relative' the one below the list item."""
    rules = RULES.get(model, {})
    result = Branch()
    for name, child in spec.children.items():
        path = f"{full}{name}"
        rule = rules.get(path, Rule())
        if rule.key is None or _hidden(child):
            continue
        key = rule.key or _default_key(child)
        node: Node
        if (model, path) in EMBEDDED:
            entry = adjusted_model(model).children[EMBEDDED[model, path]]
            assert isinstance(entry, NodeSpec), path
            item = _branch(entry, model, f"{entry.name}.", "")
            node = Listing(item, entry, model, f"{relative}{name}", required=True)
        elif isinstance(child, FieldSpec):
            node = Leaf(child, model, f"{relative}{name}", rule.invert)
        elif child.is_list:
            item = _branch(child, model, f"{path}.", "")
            if not load_model(model).is_legacy_page:
                uuid = FieldSpec("uuid", "UuidField", "")
                item.children["uuid"] = Leaf(uuid, model, "uuid")
            node = Listing(item, child, model, f"{relative}{name}")
        else:
            node = _hoist(_branch(child, model, f"{path}.", f"{relative}{name}."))
        if key == ".":
            assert isinstance(node, Branch), path
            for inner, grandchild in node.children.items():
                _put(result, inner, grandchild)
        else:
            _put(result, key, node)
    return result


def _hoist(branch: Branch) -> Branch | Listing:
    """A container around a single list adds nothing, show the list itself."""
    children = list(branch.children.values())
    return children[0] if len(children) == 1 and isinstance(children[0], Listing) else branch


@functools.cache
def yaml_tree() -> Branch:
    root = Branch()
    for section in SECTIONS:
        spec, prefix = adjusted_model(section.model), ""
        for part in filter(None, section.path.split(".")):
            child = spec.children[part]
            assert isinstance(child, NodeSpec)
            spec, prefix = child, f"{prefix}{part}."
        _put(root, section.key, _hoist(_branch(spec, section.model, prefix, prefix)))
    for path, shorthand in SHORTHANDS.items():
        node: Node = root
        for part in path.split("."):
            node = node.item if isinstance(node, Listing) else node
            assert isinstance(node, Branch), path
            node = node.children[part]
        branch = node.item if isinstance(node, Listing) else node
        assert isinstance(branch, Branch), path
        branch.shorthand = shorthand
    return root


class Mapped(BaseModel):
    """Base class of all generated models."""

    model_config = ConfigDict(extra="forbid", protected_namespaces=())
    branch: ClassVar[Branch]

    @model_validator(mode="before")
    @classmethod
    def _canonical_keys(cls, raw: object) -> object:
        if isinstance(raw, dict):
            raw = _canonical(cls.branch, raw)
        if cls.branch.shorthand:
            raw = cls.branch.shorthand(raw)
        return raw if not isinstance(raw, dict) else _canonical(cls.branch, raw)

    def as_dict(self) -> dict[str, Any]:
        return self.model_dump(by_alias=True, exclude_unset=True)

    @classmethod
    def validate_yaml(cls, data: object) -> Self:
        return cls.model_validate(data)


def _canonical(branch: Branch, raw: Mapping[Any, object]) -> dict[str, object]:
    known = {_fold(key): key for key in branch.children}
    result: dict[str, object] = {}
    for key, value in raw.items():
        name = known.get(_fold(str(key)))
        if name is None:
            result[str(key)] = value  # rejected by Pydantic or consumed by a shorthand
        elif result.get(name) is not None and value is not None:
            raise ValueError(f"'{key}' is given twice, in different spellings")
        elif value is not None:  # an empty value in YAML means 'not set'
            result[name] = value
    return result


def _parser(leaf: Leaf) -> Callable[[object], str]:
    def convert(raw: object) -> str:
        value = fields.parse(leaf.spec, raw)
        return {"1": "0", "0": "1"}[value] if leaf.invert else value

    return convert


def _build(name: str, branch: Branch) -> type[Mapped]:
    definitions: dict[str, Any] = {}
    for key, child in branch.children.items():
        annotation: Any
        required = False
        if isinstance(child, Leaf):
            annotation = Annotated[str, BeforeValidator(_parser(child))]
            required = child.required
        elif isinstance(child, Listing):
            required = child.required or (name == "Config" and key in REQUIRED_SECTIONS)
            entry = _build(f"{name}.{key}", child.item)
            annotation = list[entry]  # type: ignore[valid-type]
            if child.required:
                annotation = Annotated[annotation, Field(min_length=1)]
            if child.spec.is_keyed:
                interface = Annotated[str, StringConstraints(pattern=_INTERFACE_NAME)]
                annotation = dict[interface, entry]  # type: ignore[valid-type]
        else:
            annotation = _build(f"{name}.{key}", child)
            required = any(isinstance(c, Leaf) and c.required for c in child.children.values())
            if name == "Config":  # sections are optional, except for the host name and interfaces
                required = key in REQUIRED_SECTIONS
        default = ... if required else None
        # the suffix keeps names like 'json' or 'copy' away from BaseModel attributes
        definitions[f"{key}_"] = (annotation, Field(default=default, alias=key))
    model: type[Mapped] = create_model(name, __base__=Mapped, **definitions)
    model.branch = branch
    return model


@functools.cache
def config_model() -> type[Mapped]:
    return _build("Config", yaml_tree())


def validate(data: Mapping[str, Any]) -> Document:
    """YAML data to the values of the OPNsense models; every problem is reported at once."""
    try:
        parsed = config_model().validate_yaml(dict(data))
    except ValidationError as error:
        raise ConfigError(_issues(error)) from None
    models = {
        section.model: Item(
            adjusted_model(section.model),
            tuple(section.key.split(".")),
            keys=_positions(yaml_tree(), section.model, ()),
        )
        for section in SECTIONS
    }
    used: set[str] = set()
    values = parsed.as_dict()
    _fill(yaml_tree(), values, (), models, used)
    return Document(models, used, set(values))


def _positions(branch: Branch, model: str, prefix: Location) -> dict[str, Location]:
    """Model path -> YAML location of all fields that are not inside a list."""
    result: dict[str, Location] = {}
    for key, child in branch.children.items():
        if isinstance(child, Branch):
            result |= _positions(child, model, (*prefix, key))
        elif child.model == model:
            result[child.path] = (*prefix, key)
    return result


def _fill(
    branch: Branch,
    data: Mapping[str, Any],
    location: Location,
    targets: Mapping[str, Item],
    used: set[str],
) -> None:
    for key, value in data.items():
        child = branch.children[key]
        here = (*location, key)
        if isinstance(child, Branch):
            _fill(child, value, here, targets, used)
            continue
        used.add(child.model)
        target = targets[child.model]
        target.locations[child.path] = here
        if isinstance(child, Leaf):
            if child.path == "uuid":
                target.key = value
            else:
                target.values[child.path] = value
            continue
        entries = value.items() if child.spec.is_keyed else enumerate(value)
        for name, entry in entries:
            item = Item(
                child.spec,
                (*here, name),
                key=str(name) if child.spec.is_keyed else "",
                keys=_positions(child.item, child.model, (*here, name)),
            )
            target.lists.setdefault(child.path, []).append(item)
            _fill(child.item, entry, item.location, {child.model: item}, used)


def _issues(error: ValidationError) -> list[Issue]:
    result = []
    bad_names: set[Location] = set()
    for entry in error.errors(include_url=False):
        location = tuple(entry["loc"])
        if any(location[: len(name)] == name for name in bad_names):
            continue  # what is below a key that should not exist does not matter
        match entry["type"]:
            case "missing":
                message = "is required"
            case "extra_forbidden":
                message = _unknown_key(location)
            case "list_type":
                given = entry["input"] if isinstance(entry["input"], dict) else {}
                moved = [MOVED.get(_pattern((*location, key))) for key in given]
                message = next(filter(None, moved), None) or "expected a list"
            case "dict_type" | "model_type" | "model_attributes_type":
                message = "expected a mapping"
            case "string_pattern_mismatch":  # only interface names are matched by Pydantic
                location = location[:-1]  # drop Pydantic's '[key]' marker
                bad_names.add(location)
                message = MOVED.get(".".join(map(str, location))) or (
                    "not an interface name, expected wan, lan or opt1, opt2, ..."
                )
            case _:
                message = str(entry.get("ctx", {}).get("error", entry["msg"]))
        result.append(Issue(location, message))
    return result


def _pattern(location: Location) -> str:
    """The way MOVED writes a location."""
    parts = [part.replace("-", "_") if isinstance(part, str) else "*" for part in location]
    if len(parts) > 2 and parts[0] == "interfaces":
        parts[1] = "*"
    return ".".join(parts)


def _unknown_key(location: Location) -> str:
    node: Node = yaml_tree()
    for part in location[:-1]:
        if isinstance(node, Listing):
            node = node.item  # 'part' is an index or an interface name
        elif isinstance(node, Branch):
            node = node.children[str(part)]
    if isinstance(node, Listing):
        node = node.item
    key = str(location[-1])
    if hint := MOVED.get(_pattern(location)):
        return f"unknown key, {hint}"
    if isinstance(node, Branch):
        close = difflib.get_close_matches(snake_case(key), node.children, n=1, cutoff=0.7)
        if close or (close := _nested(node, _fold(key))):
            return f"unknown key, did you mean '{close[0]}'?"
    return "unknown key"


def _nested(branch: Branch, folded: str) -> list[str]:
    """Paths of the keys that have this name one or more levels further down."""
    result = [key for key in branch.children if _fold(key) == folded]
    for name, child in branch.children.items():
        if isinstance(child, Branch):
            result += [f"{name}.{key}" for key in _nested(child, folded)]
    return result
