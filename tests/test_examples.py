"""The templates in docs/ have to produce what OPNsense accepts."""

import subprocess
from pathlib import Path

import pytest
import yaml
from lxml import etree

from opnsense_config_generator.schema import yaml_tree

from .conftest import EXAMPLES, Render
from .model_check import problems

# what has to be done or waited for once, the examples cannot avoid these warnings
FIRST_START = {
    "minimal": [],
    "full": ["dnscrypt_proxy"],
    "plugins": [
        "clamav.enabled",
        "zerotier.networks[0].network_id",
        "netbird.authentication.setup_key",
    ],
    "plugins-required": ["clamav.enabled"],
    "carp-1": ["dnscrypt_proxy"],
    "carp-2": ["dnscrypt_proxy"],
}


@pytest.mark.parametrize("name", EXAMPLES)
def test_example_matches_the_opnsense_models(name: str, render: Render) -> None:
    output, warnings = render(name)
    assert problems(output.read_bytes()) == []
    assert [warning.partition(":")[0] for warning in warnings] == FIRST_START[name]


@pytest.mark.parametrize("name", EXAMPLES)
def test_output_is_reproducible(name: str, render: Render) -> None:
    first = render(name)[0].read_bytes()
    assert render(name)[0].read_bytes() == first


def test_examples_show_every_section(render: Render) -> None:
    full, plugins = (
        yaml.safe_load(render(name)[0].with_suffix(".yaml").read_text())
        for name in ("full", "plugins")
    )
    assert {*full, *plugins} == set(yaml_tree().children)


def test_files_are_private(render: Render) -> None:
    output, _ = render("minimal")
    assert output.stat().st_mode & 0o777 == 0o600
    assert output.with_suffix(".yaml").stat().st_mode & 0o777 == 0o600


def test_carp_nodes_differ_only_where_they_should(render: Render) -> None:
    first, second = (etree.parse(render(name)[0]).getroot() for name in ("carp-1", "carp-2"))

    def texts(root: etree._Element, path: str) -> list[str]:
        return [node.text or "" for node in root.findall(path)]

    for path in ("virtualip/vip/subnet", "virtualip/vip/vhid", "virtualip/vip/password"):
        assert texts(first, path) == texts(second, path) != []
    assert set(texts(first, "virtualip/vip/advskew")) == {"0"}
    assert set(texts(second, "virtualip/vip/advskew")) == {"100"}
    assert texts(first, "hasync/synchronizetoip") == ["192.0.2.66"]
    assert texts(second, "hasync/synchronizetoip") == [""]  # the backup never pushes
    zones = "OPNsense/bind/domain/domains/domain/type"
    assert (set(texts(first, zones)), set(texts(second, zones))) == ({"primary"}, {"secondary"})


@pytest.mark.parametrize(("name", "purpose"), [("server", "sslserver"), ("client", "sslclient")])
def test_generated_certificates_can_be_used(name: str, purpose: str, secrets: Path) -> None:
    """OpenVPN clients with 'remote-cert-tls server' insist on the key usage extension."""
    values = yaml.safe_load(secrets.read_text())
    authority, certificate = secrets.with_name("ca.crt"), secrets.with_name(f"{name}.crt")
    authority.write_text(values["ca_crt"])
    certificate.write_text(values[f"{name}_crt"])
    command = ["openssl", "verify", "-x509_strict", "-purpose", purpose, "-CAfile", authority]
    subprocess.run([*command, certificate], check=True)
    usage = subprocess.run(
        ["openssl", "x509", "-noout", "-ext", "keyUsage", "-in", certificate],
        check=True,
        capture_output=True,
        text=True,
    )
    assert "Digital Signature" in usage.stdout
