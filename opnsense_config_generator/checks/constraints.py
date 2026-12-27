"""The <Constraints> of the model definitions (OPNsense/Base/Constraints)."""

import operator
from collections import Counter
from collections.abc import Iterator

from ..document import Document, Item
from ..errors import Issue
from ..layout import SECTIONS
from ..reference import Constraint
from ..references import leaves
from ..values import parse_address

_COMPARISONS = {
    "gt": operator.gt,
    "gte": operator.ge,
    "lt": operator.lt,
    "lte": operator.le,
    "eq": operator.eq,
    "neq": operator.ne,
}
_BETWEEN_ENTRIES = ("UniqueConstraint", "NgxUniqueDefaultServerConstraint")


def check(document: Document) -> Iterator[Issue]:
    for model in dict.fromkeys(section.model for section in SECTIONS):
        yield from _check_item(document[model])


def _check_item(item: Item) -> Iterator[Issue]:
    for path, spec in leaves(item.spec):
        for constraint in spec.constraints:
            if constraint.kind not in _BETWEEN_ENTRIES and _violated(item, path, constraint):
                yield item.issue(path, constraint.message)
    for entries in item.lists.values():
        if entries:
            for path, spec in leaves(entries[0].spec):
                for constraint in spec.constraints:
                    if constraint.kind == "UniqueConstraint":
                        yield from _duplicates(entries, path, spec.required, constraint)
                    elif path == "default_server":
                        yield from _default_servers(entries)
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
        case "AllOrNoneConstraint":
            return len({item.filled(field) for field in (path, *others)}) > 1
        case "ComparedToFieldConstraint":
            compare = _COMPARISONS[constraint.operator]
            mine, other = item[path], item[others[0]]
            return bool(mine and other) and not compare(float(mine), float(other))
        case "NgxBusyBufferConstraint":
            return path == "proxy_busy_buffers_size" and _wrong_buffers(item)
        case "NaxsiIdentifierConstraint":
            return not _valid_rule_id(item)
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


def _wrong_buffers(item: Item) -> bool:
    single, count, size, busy = (
        int(item[field] or 0)
        for field in (
            "proxy_buffer_size",
            "proxy_buffers_count",
            "proxy_buffers_size",
            "proxy_busy_buffers_size",
        )
    )
    if not busy:
        return False
    return busy < max(single, size) or (count > 0 and size > 0 and (count - 1) * size < busy)


def _valid_rule_id(rule: Item) -> bool:
    try:
        numbers = [int(part) for part in rule["identifier"].split(",")]
    except ValueError:
        return False
    if rule["match_type"] != "wl":
        return len(numbers) == 1 and numbers[0] >= 1000
    return numbers == [0] or all(n > 0 for n in numbers) or all(n < 0 for n in numbers)


def _default_servers(servers: list[Item]) -> Iterator[Issue]:
    seen: list[tuple[int, str, str]] = []
    for server in servers:
        if not server.on("default_server"):
            continue
        mine = [_listen_address(text) for text in server.parts("listen_http_address")]
        for version, address, port in mine:
            for other_version, other_address, other_port in seen:
                if (version, port) == (other_version, other_port) and (
                    address == other_address or {address, other_address} & {"", "::"}
                ):
                    message = f"there is already a default server for port {port}"
                    yield server.issue("default_server", message)
        seen += mine


def _listen_address(text: str) -> tuple[int, str, str]:
    host, _, port = text.rpartition(":")
    address = parse_address(host.strip("[]"))
    return (address.version if address else 4), str(address or ""), port
