"""Template, YAML and key handling: nothing may be guessed, dropped or reported vaguely."""

from pathlib import Path

import pytest

from opnsense_config_generator.errors import ConfigError
from opnsense_config_generator.template import render_template
from opnsense_config_generator.yaml_loader import load_yaml

from .support import errors, generate


def test_scalars_stay_as_written() -> None:
    data = load_yaml("{a: no, b: on, c: 0777, d: 10e3, e: 00:11:22:33:44:55, f: true, g: ~}")
    assert data == {
        "a": "no",
        "b": "on",
        "c": "0777",
        "d": "10e3",
        "e": "00:11:22:33:44:55",
        "f": True,
        "g": None,
    }


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("a: 1\na: 2", "YAML line 2, column 1: duplicate key 'a'"),
        ("a: [1", "YAML line 1, column 6: "),
        ("- a", "YAML: expected a mapping at the top level"),
        ("{[a]: 1}", "mapping keys must be plain text"),
    ],
)
def test_broken_yaml(text: str, message: str) -> None:
    with pytest.raises(ConfigError) as caught:
        load_yaml(text)
    assert message in str(caught.value)


def _render(tmp_path: Path, text: str) -> str:
    template = tmp_path / "config.yaml.j2"
    template.write_text(text)
    return render_template(template)


def test_template_functions(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "secrets.yaml").write_text("key: value")
    monkeypatch.setenv("NAME", "fw")
    monkeypatch.chdir(tmp_path)
    assert _render(tmp_path, "{{ env.NAME }} {{ load_yaml('secrets.yaml').key }}") == "fw value"


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("\n{{ env.MISSING_VARIABLE }}", "config.yaml.j2:2: 'os._Environ object' has no attribute"),
        ("\n{{ env.MISSING_VARIABLE | tojson }}", "config.yaml.j2:2: 'os._Environ object' has no"),
        ("\n\n{% if %}", "config.yaml.j2:3: "),
        ("{{ load_yaml('missing.yaml') }}", "missing.yaml"),
    ],
)
def test_template_errors_name_the_line(tmp_path: Path, text: str, message: str) -> None:
    with pytest.raises(ConfigError) as caught:
        _render(tmp_path, text)
    assert message in str(caught.value)


def test_missing_template(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="template not found: none.j2"):
        render_template(tmp_path / "none.j2")


@pytest.mark.parametrize(
    ("extra", "message"),
    [
        ("firewall: {}", "firewall: unknown key"),
        ("system: {hostnam: x}", "system.hostnam: unknown key, did you mean 'hostname'?"),
        (
            "filter: {rules: [{interface: lan, acton: pass}]}",
            "filter.rules[0].acton: unknown key, did you mean 'action'?",
        ),
        ("unbound: {prefetch: true}", "unknown key, did you mean 'advanced.prefetch'?"),
        ("interfaces: {dmz: {if: vtnet2}}", "interfaces.dmz: not an interface name, expected wan"),
        ("system: {hostname: }", "system.hostname: must not be empty"),
        ("filter: {rules: {interface: lan}}", "filter.rules: expected a list"),
        ("filter: {rules: [lan]}", "filter.rules[0]: expected a mapping"),
        ("vlans: [{if: vtnet1, tag: [1, 2], vlanif: vlan0.1.1}]", "expected a single value, not a"),
        ("dnsmasq: {no-hosts: true, no_hosts: true}", "is given twice, in different spellings"),
    ],
)
def test_wrong_keys_and_shapes(extra: str, message: str) -> None:
    assert any(message in error for error in errors(extra)), errors(extra)


@pytest.mark.parametrize(
    ("extra", "message"),
    [
        ("system: {dnsserver: [192.0.2.53]}", "system.dnsserver: unknown key, renamed to 'dns_"),
        ("interfaces: {interfaces: {wan: {}}}", "list the entries directly under 'interfaces:'"),
        ("interfaces: {wan: {disableipv6: true}}", "use 'interface_settings.disableipv6'"),
        ("filter: {rules: [{type: pass}]}", "filter.rules[0].type: unknown key, renamed to 'ac"),
        ("filter: {rules: [{source: {address: 192.0.2.1}}]}", "source.address: unknown key, use"),
        ("filter: {rules: [{associated-rule-id: x}]}", "use 'pass' in 'nat.port_forwards'"),
        ("cron: {jobs: []}", "cron: list the entries directly under 'cron:'"),
        ("vlans: {vlans: []}", "vlans: list the entries directly under 'vlans:'"),
    ],
)
def test_keys_of_version_1_are_explained(extra: str, message: str) -> None:
    assert any(message in error for error in errors(extra)), errors(extra)


@pytest.mark.parametrize(
    ("extra", "location"),
    [
        ('tunables: [{tunable: a.b, value: "x\\x01"}]', "tunables[0].value"),
        (
            "virtualip: [{interface: lan, mode: carp, address: 192.0.2.9/26, vhid: 1,"
            ' password: "x\\x01"}]',
            "virtualip[0].password",
        ),
        ('aliases: [{name: a, type: host, content: ["192.0.2.5\\x01"]}]', "aliases[0].content"),
        (
            'system: {users: [{name: root, password: x, description: "x\\x01"}]}',
            "system.users[0].description",
        ),
        (
            'bind: {rndcsecret: QUFB, domains: [{domainname: "x\\x01", serial: 1}]}',
            "bind.domains[0].domainname",
        ),
    ],
)
def test_control_characters_cannot_be_stored_in_xml(extra: str, location: str) -> None:
    assert errors(extra) == [f"{location}: must not contain the control character U+0001"]


def test_bridge_flag_of_version_1_is_explained() -> None:
    (error,) = errors("bridges: [{bridgeif: bridge0, members: [lan], stp: true}]")
    assert error == "bridges[0]: 'stp' lists interfaces, use 'enablestp: true' and 'proto: stp'"


def test_all_errors_are_reported_at_once() -> None:
    found = errors("""
        system: {timezone: Mars/Base}
        vlans: [{if: vtnet1, tag: 5000, vlanif: vlan0.1.1}]
    """)
    assert [error.partition(":")[0] for error in found] == ["system.timezone", "vlans[0].tag"]


def test_spelling_variants_of_keys() -> None:
    root = generate("interfaces: {wan: {dhcp6-ia-pd-len: 4, ipaddrv6: dhcp6}, lan: {descr: LAN}}")
    assert root.findtext("interfaces/wan/dhcp6-ia-pd-len") == "4"
    assert root.findtext("interfaces/lan/descr") == "LAN"


def test_shorthands() -> None:
    root = generate("""
        system: {dns_servers: [192.0.2.53, {address: 192.0.2.54}]}
        filter:
          rules:
            - {interface: lan, source: lan, destination: [192.0.2.0/24, 198.51.100.0/24]}
            - {interface: lan, source: {any: true, port: 53}, protocol: UDP}
    """)
    assert [node.text for node in root.findall("system/dnsserver")] == ["192.0.2.53", "192.0.2.54"]
    first, second = root.findall("OPNsense/Firewall/Filter/rules/rule")
    assert first.findtext("source_net") == "lan"
    assert first.findtext("destination_net") == "192.0.2.0/24,198.51.100.0/24"
    assert (second.findtext("source_net"), second.findtext("source_port")) == ("any", "53")
