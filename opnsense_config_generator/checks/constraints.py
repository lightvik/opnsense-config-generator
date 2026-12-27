"""The <Constraints> of the model definitions (OPNsense/Base/Constraints)."""

from collections import Counter
from collections.abc import Iterator

from ..document import Document, Item
from ..errors import Issue
from ..layout import SECTIONS
from ..reference import Constraint
from ..references import leaves


def check(document: Document) -> Iterator[Issue]:
    for model in dict.fromkeys(section.model for section in SECTIONS):
        yield from _check_item(document[model])


def _check_item(item: Item) -> Iterator[Issue]:
    for path, spec in leaves(item.spec):
        for constraint in spec.constraints:
            if constraint.kind != "UniqueConstraint" and _violated(item, path, constraint):
                yield item.issue(path, constraint.message)
    for entries in item.lists.values():
        if entries:
            for path, spec in leaves(entries[0].spec):
                for constraint in spec.constraints:
                    if constraint.kind == "UniqueConstraint":
                        yield from _duplicates(entries, path, spec.required, constraint)
        for entry in entries:
            yield from _check_item(entry)


def _violated(item: Item, path: str, constraint: Constraint) -> bool:
    prefix = path.rpartition(".")[0]
    others = [f"{prefix}.{name}" if prefix else name for name in constraint.fields]
    match constraint.kind:
        case "DependConstraint":
            return not item.filled(path) and any(item.filled(other) for other in others)
        case "SetConstraint":
            return not item[path] and any(item[other] for other in others)
        case "SetIfConstraint":
            return not item.filled(path) and item[others[0]] == constraint.check
        case "SingleSelectConstraint":
            return item.filled(path) and any(item.filled(other) for other in others)
        case _:
            raise NotImplementedError(constraint.kind)


def _duplicates(
    entries: list[Item], path: str, required: bool, constraint: Constraint
) -> Iterator[Issue]:
    def key(entry: Item) -> tuple[str, ...]:
        values = (entry[path], *(entry[field] for field in constraint.fields))
        return tuple(value.lower() for value in values) if constraint.ignore_case else values

    count = Counter(key(entry) for entry in entries)
    for entry in entries:
        if count[key(entry)] > 1 and (required or entry.filled(path)):
            yield entry.issue(path, constraint.message)
