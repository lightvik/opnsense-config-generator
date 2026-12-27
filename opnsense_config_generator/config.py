"""The pipeline behind the command line: template -> YAML -> validated document -> config.xml."""

import os
from pathlib import Path

from .checks import check
from .document import Document
from .errors import ConfigError
from .prepare import prepare
from .references import resolve_references
from .schema import validate
from .template import render_template
from .writer import to_xml
from .yaml_loader import load_yaml


def parse(yaml_text: str, source: str = "YAML") -> tuple[Document, list[str]]:
    """Validated document and warnings; ConfigError lists everything that is wrong."""
    document = validate(load_yaml(yaml_text, source))
    issues = prepare(document)
    issues += resolve_references(document)
    if issues:
        raise ConfigError(issues)
    errors, warnings = check(document)
    if errors:
        raise ConfigError(errors)
    return document, [str(warning) for warning in warnings]


def generate(yaml_text: str, source: str = "YAML") -> tuple[bytes, list[str]]:
    document, warnings = parse(yaml_text, source)
    return to_xml(document), warnings


def run(template: Path, intermediate: Path, output: Path) -> list[str]:
    """Renders the template and writes both files, readable by the owner only."""
    yaml_text = render_template(template)
    _write_private(intermediate, yaml_text.encode())
    xml, warnings = generate(yaml_text, str(intermediate))
    _write_private(output, xml)
    return warnings


def _write_private(path: Path, data: bytes) -> None:
    """Both files contain password hashes, private keys and shared secrets."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.unlink(missing_ok=True)
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as stream:
        stream.write(data)
