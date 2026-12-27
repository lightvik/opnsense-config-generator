"""The migrations, validations and templates of OPNsense itself, see tests/opnsense/Dockerfile."""

import os
import subprocess

import pytest

from .conftest import EXAMPLES, Render

IMAGE = os.environ.get("OPNSENSE_STAND", "")


@pytest.mark.skipif(not IMAGE, reason="OPNSENSE_STAND does not name the image of tests/opnsense")
@pytest.mark.parametrize("name", EXAMPLES)
def test_opnsense_accepts_the_example(name: str, render: Render) -> None:
    path, _ = render(name)
    with path.open("rb") as stream:
        result = subprocess.run(
            ["docker", "run", "--rm", "-i", IMAGE],
            stdin=stream,
            stdout=subprocess.PIPE,
            text=True,
            check=False,
        )
    assert result.stdout == ""
    assert result.returncode == 0
