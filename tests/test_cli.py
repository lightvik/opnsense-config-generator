from pathlib import Path

import pytest

from opnsense_config_generator.cli import main
from opnsense_config_generator.version import TOOL_VERSION

from .support import full_yaml


@pytest.fixture(autouse=True)
def _working_directory(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)


def test_render_uses_the_documented_defaults(capsys: pytest.CaptureFixture[str]) -> None:
    Path("config.yaml.j2").write_text(full_yaml(""))
    assert main(["render"]) == 0
    assert Path("build/config.xml").read_bytes().startswith(b"<?xml")
    assert Path("build/config.yaml").exists()
    assert "Generated: build/config.xml" in capsys.readouterr().out


def test_warnings_do_not_stop_the_output(capsys: pytest.CaptureFixture[str]) -> None:
    Path("config.yaml.j2").write_text(full_yaml("bind: {rndcsecret: QUFB}"))
    assert main(["render"]) == 0
    assert "warning: bind: has no effect" in capsys.readouterr().err


def test_errors_keep_the_previous_output(capsys: pytest.CaptureFixture[str]) -> None:
    Path("build").mkdir()
    Path("build/config.xml").write_text("previous")
    Path("config.yaml.j2").write_text(full_yaml("vlans: [{if: vtnet1}]\nunknown: 1"))
    assert main(["render"]) == 1
    assert Path("build/config.xml").read_text() == "previous"
    output = capsys.readouterr().err
    assert output.startswith("3 error(s), config.xml was not written:")
    assert "  vlans[0].tag: is required" in output
    assert "  unknown: unknown key" in output


def test_missing_template(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["render"]) == 1
    assert "config.yaml.j2" in capsys.readouterr().err


def test_schema(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["schema", "virtualip"]) == 0
    output = capsys.readouterr().out
    assert output.startswith("## virtualip")
    assert "vhid:" in output
    with pytest.raises(SystemExit, match="2"):
        main(["schema", "nonsense"])
    assert "invalid choice: 'nonsense'" in capsys.readouterr().err


def test_version(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit, match="0"):
        main(["--version"])
    assert capsys.readouterr().out.strip() == TOOL_VERSION
