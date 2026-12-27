"""The validated configuration, organised the way OPNsense stores it."""

from collections.abc import Iterator, Mapping
from dataclasses import dataclass, field

from .errors import Issue, Location, format_location
from .reference import FieldSpec, NodeSpec


@dataclass(eq=False)
class Item:
    """One model or one entry of a repeated element.

    Values are config.xml text keyed by their dotted path below this item. Only values that differ
    from the model default because the user or prepare.py set them are present.
    """

    spec: NodeSpec
    location: Location
    key: str = ""  # uuid attribute, or the element name for <interfaces>
    values: dict[str, str] = field(default_factory=dict)
    lists: dict[str, list["Item"]] = field(default_factory=dict)
    locations: dict[str, Location] = field(default_factory=dict)  # where the values were given
    keys: Mapping[str, Location] = field(default_factory=dict)  # where values can be given

    def field_spec(self, path: str) -> FieldSpec:
        node: FieldSpec | NodeSpec = self.spec
        for part in path.split("."):
            assert isinstance(node, NodeSpec), path
            node = node.children[part]
        assert isinstance(node, FieldSpec), path
        return node

    def __getitem__(self, path: str) -> str:
        value = self.values.get(path)
        return self.field_spec(path).default if value is None else value

    def on(self, path: str) -> bool:
        return self[path] == "1"

    def filled(self, path: str) -> bool:
        """The opposite of BaseField::isEmpty(), which also calls a zero empty."""
        return self[path] not in ("", "0")

    def items(self, path: str) -> list["Item"]:
        return self.lists.get(path, [])

    def parts(self, path: str) -> list[str]:
        return [part for part in self[path].split(",") if part]

    def issue(self, path: str, message: str) -> Issue:
        location = self.locations.get(path) or self.keys.get(path) or self.location
        return Issue(location, message)

    def label(self, path: str) -> str:
        """The field as the user knows it, for messages about another field."""
        location = self.keys.get(path, self.location)
        return format_location(location[len(self.location) :]) or path

    def walk(self) -> Iterator["Item"]:
        yield self
        for entries in self.lists.values():
            for entry in entries:
                yield from entry.walk()


class Document:
    """All models by name; models that the YAML does not mention hold their defaults."""

    def __init__(self, models: dict[str, Item], used: set[str], sections: set[str]) -> None:
        self.models = models
        self.used = used  # models to be written
        self.sections = sections  # top level YAML keys

    def __getitem__(self, model: str) -> Item:
        return self.models[model]

    def items(self, model: str, path: str) -> list[Item]:
        return self.models[model].items(path)

    def find(self, model: str, path: str, key: str) -> Item | None:
        """The entry that a resolved reference (UUID) points to."""
        return next((item for item in self.items(model, path) if item.key == key), None)
