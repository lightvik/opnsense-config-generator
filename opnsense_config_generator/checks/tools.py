"""Helpers for rules that many plugins share."""

from collections import Counter
from collections.abc import Iterator, Mapping, Sequence

from ..document import Item
from ..errors import Issue


def require(item: Item, reason: str, *fields: str) -> Iterator[Issue]:
    """Fields that have to be filled in because of 'reason'."""
    for field in fields:
        if not item[field]:
            yield item.issue(field, f"is required {reason}")


def require_given(item: Item, reason: str, *fields: str) -> Iterator[Issue]:
    """The same for fields whose default is a password that everybody knows."""
    for field in fields:
        if not item.values.get(field):
            yield item.issue(field, f"is required {reason}, the default is publicly known")


def require_for(item: Item, field: str, needed: Mapping[str, Sequence[str]]) -> Iterator[Issue]:
    """Fields that one of the choices of 'field' needs."""
    fields = needed.get(item[field], ())
    yield from require(item, f"for {item.label(field)} '{item[field]}'", *fields)


def unique(items: Sequence[Item], field: str) -> Iterator[Issue]:
    count = Counter(item[field] for item in items)
    for item in items:
        if count[item[field]] > 1:
            yield item.issue(field, f"'{item[field]}' is used twice")
