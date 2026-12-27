"""Short ways to run the generator on a few lines of YAML."""

import copy
from typing import Any

import yaml
from lxml import etree

from opnsense_config_generator import config
from opnsense_config_generator.errors import ConfigError

BASE = """
system:
  hostname: fw
  domain: example.com
  users:
    - {name: root, password: $6$salt$hash}
interfaces:
  wan: {if: vtnet0, ipaddr: 203.0.113.2/28}
  lan: {if: vtnet1, ipaddr: 192.0.2.1/26}
"""


def _merge(base: Any, extra: Any) -> Any:
    if isinstance(base, dict) and isinstance(extra, dict):
        return base | {key: _merge(base.get(key), value) for key, value in extra.items()}
    return copy.deepcopy(extra)


def full_yaml(extra: str) -> str:
    """BASE with the given sections merged in; lists are replaced. Everything stays text."""
    parts = [yaml.load(text, Loader=yaml.BaseLoader) for text in (BASE, extra)]
    return yaml.safe_dump(_merge(parts[0], parts[1] or {}), sort_keys=False, allow_unicode=True)


def generate(extra: str = "") -> etree._Element:
    return etree.fromstring(config.generate(full_yaml(extra))[0])


def errors(extra: str) -> list[str]:
    try:
        config.generate(full_yaml(extra))
    except ConfigError as error:
        return [str(issue) for issue in error.issues]
    return []


def warnings(extra: str) -> list[str]:
    return config.generate(full_yaml(extra))[1]
