"""YAML loader that never guesses types.

config.xml only stores text, so 'no', '0777', '10e3' or '00:11:22:33:44:55' must arrive exactly as
written. Only null and true/false keep a meaning of their own. Duplicate keys are an error.
"""

import re
from typing import Any

import yaml

from .errors import ConfigError, Issue

_BOOL = ("tag:yaml.org,2002:bool", re.compile(r"^(?:true|True|TRUE|false|False|FALSE)$"))
_NULL = ("tag:yaml.org,2002:null", re.compile(r"^(?:~|null|Null|NULL|)$"))
_MERGE = ("tag:yaml.org,2002:merge", re.compile(r"^<<$"))


class _Loader(yaml.SafeLoader):
    # keyed by the first character of the plain scalar
    yaml_implicit_resolvers = {
        **{first: [_BOOL] for first in "tTfF"},
        **{first: [_NULL] for first in ("~", "n", "N", "")},
        "<": [_MERGE],
    }

    def construct_mapping(self, node: yaml.MappingNode, deep: bool = False) -> dict[Any, Any]:
        self.flatten_mapping(node)
        seen: dict[str, yaml.Mark] = {}
        for key, _ in node.value:
            if not isinstance(key, yaml.ScalarNode):
                raise yaml.constructor.ConstructorError(
                    None, None, "mapping keys must be plain text", key.start_mark
                )
            if key.value in seen:
                raise yaml.constructor.ConstructorError(
                    None, None, f"duplicate key '{key.value}'", key.start_mark
                )
            seen[key.value] = key.start_mark
        return super().construct_mapping(node, deep=deep)


def load_yaml(text: str, source: str = "YAML") -> dict[str, Any]:
    try:
        # _Loader derives from SafeLoader and only builds plain containers and scalars
        data = yaml.load(text, Loader=_Loader)  # noqa: S506
    except yaml.YAMLError as error:
        mark = getattr(error, "problem_mark", None)
        where = f" line {mark.line + 1}, column {mark.column + 1}" if mark else ""
        problem = getattr(error, "problem", None) or str(error)
        raise ConfigError([Issue((), f"{source}{where}: {problem}")]) from error
    if data is None:
        data = {}
    if not isinstance(data, dict):
        raise ConfigError([Issue((), f"{source}: expected a mapping at the top level")])
    return data
