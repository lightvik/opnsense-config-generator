import re
from pathlib import Path

import pytest

from opnsense_config_generator.describe import describe
from opnsense_config_generator.schema import yaml_tree
from opnsense_config_generator.version import OPNSENSE_VERSION, TOOL_VERSION

ROOT = Path(__file__).resolve().parent.parent
MARKDOWN = [
    *ROOT.glob("*.md"),
    *(ROOT / "docs").rglob("*.md"),
    ROOT / "opnsense_reference/README.md",
]
WRITTEN = [ROOT / "README.md", *(path for path in (ROOT / "docs").rglob("*") if path.is_file())]
REFERENCE = ROOT / "docs" / "reference.md"


def _name(path: Path) -> str:
    return str(path.relative_to(ROOT))


def test_reference_is_current() -> None:
    """How to regenerate it: docs/development.md."""
    assert REFERENCE.read_text().endswith(describe())


def test_readme_names_the_version_and_every_section() -> None:
    readme = (ROOT / "README.md").read_text()
    assert f"**OPNsense {OPNSENSE_VERSION}**" in readme
    assert f"opnsense-{OPNSENSE_VERSION}_v{TOOL_VERSION}" in readme
    table = readme.partition("## Поддерживаемые разделы")[2].partition("\n## ")[0]
    first_column = re.findall(r"^\|([^|]*)\|", table, re.MULTILINE)
    named = {name for cell in first_column for name in re.findall(r"`(\w+)`", cell)}
    assert named == set(yaml_tree().children)


def _anchors(path: Path) -> set[str]:
    headings = re.findall(r"^#+ (.*)$", path.read_text(), re.MULTILINE)
    return {re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-") for heading in headings}


@pytest.mark.parametrize("path", MARKDOWN, ids=_name)
def test_links_work(path: Path) -> None:
    broken = []
    for link in re.findall(r"\]\(([^)\s]+)\)", path.read_text()):
        if link.startswith("https://"):
            continue
        name, _, anchor = link.partition("#")
        target = path.parent / name if name else path
        if not target.exists() or (anchor and anchor not in _anchors(target)):
            broken.append(link)
    assert broken == []


@pytest.mark.parametrize("path", [path for path in WRITTEN if path != REFERENCE], ids=_name)
def test_only_documentation_addresses(path: Path) -> None:
    allowed = (
        r"0\.0\.0\.[01]|127\.|192\.0\.[02]\.|198\.1[89]\.|198\.51\.100\.|203\.0\.113\.|255\."
        r"|10\.0\.0\.0/8|100\.64\.|169\.254\.0\.0/16|172\.16\.0\.0/12|192\.168\.|9\.9\.9\.9"
    )
    found = re.findall(r"(?<![\d.])\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}(?:/\d+)?", path.read_text())
    assert [address for address in found if not re.match(allowed, address)] == []
