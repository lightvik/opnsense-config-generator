import os
import shutil
import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

from opnsense_config_generator import config

DOCS = Path(__file__).resolve().parent.parent / "docs"

# name -> template, environment
EXAMPLES = {
    "minimal": ("minimal_config.yaml.j2", {"ROOT_PASSWORD": "example"}),
    "full": ("full_config.yaml.j2", {}),
    "plugins": ("plugins_config.yaml.j2", {}),
    "plugins-required": ("../tests/plugins_required.yaml.j2", {}),
    "carp-1": ("examples/carp-pair/config.yaml.j2", {"NODE": "1"}),
    "carp-2": ("examples/carp-pair/config.yaml.j2", {"NODE": "2"}),
}

type Render = Callable[[str], tuple[Path, list[str]]]


@pytest.fixture(scope="session")
def secrets(tmp_path_factory: pytest.TempPathFactory) -> Path:
    missing = [tool for tool in ("openssl", "ssh-keygen") if shutil.which(tool) is None]
    if missing and not os.environ.get("CI"):
        pytest.skip(f"docs/make-secrets.sh needs {', '.join(missing)}")
    path = tmp_path_factory.mktemp("secrets") / "secrets.yaml"
    subprocess.run(["sh", DOCS / "make-secrets.sh", path], check=True, capture_output=True)
    return path


@pytest.fixture
def render(secrets: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Render:
    """Generates an example, returns the path of config.xml and the warnings."""

    def run(name: str) -> tuple[Path, list[str]]:
        template, environment = EXAMPLES[name]
        monkeypatch.setenv("SECRETS_FILE", str(secrets))
        for variable, value in environment.items():
            monkeypatch.setenv(variable, value)
        output = tmp_path / f"{name}.xml"
        return output, config.run(DOCS / template, tmp_path / f"{name}.yaml", output)

    return run
