"""Error type shared by every stage of the pipeline."""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass

type Location = tuple[str | int, ...]


def format_location(location: Sequence[str | int]) -> str:
    """('filter', 'rules', 0, 'source') -> 'filter.rules[0].source'."""
    text = ""
    for part in location:
        if isinstance(part, int):
            text += f"[{part}]"
        else:
            text += f".{part}" if text else part
    return text


@dataclass(frozen=True)
class Issue:
    location: Location
    message: str

    def __str__(self) -> str:
        where = format_location(self.location)
        return f"{where}: {self.message}" if where else self.message


class ConfigError(Exception):
    """The input cannot be turned into a config.xml that OPNsense would accept."""

    def __init__(self, issues: Iterable[Issue]) -> None:
        self.issues = tuple(issues)
        super().__init__("\n".join(str(issue) for issue in self.issues))
