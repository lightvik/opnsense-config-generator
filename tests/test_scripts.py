import subprocess

import check_new_opnsense_release as release
import pytest
import sync_opnsense_reference as sync


def test_newest_release_is_found_by_number() -> None:
    tags = ["26.1.6", "26.7.9", "26.7.11", "26.7", "27.1.a", "26.7.r2", "26.7.2", "v1"]
    assert release.newest_stable(tags) == "26.7.11"
    assert release.newest_stable(["27.1.b"]) is None


@pytest.mark.parametrize(("tags", "code"), [(["1.1"], 0), (["1.1", "99.7.1"], 2), ([], 1)])
def test_exit_code(tags: list[str], code: int, monkeypatch: pytest.MonkeyPatch, capsys) -> None:
    monkeypatch.setattr(release, "remote_tags", lambda: tags)
    assert release.main() == code
    assert ("NEW RELEASE DETECTED: 99.7.1" in capsys.readouterr().out) == (code == 2)


@pytest.mark.parametrize(("failures", "code"), [(1, 0), (3, 0), (4, 1)])
def test_unreachable_repository(failures: int, code: int, monkeypatch: pytest.MonkeyPatch) -> None:
    attempts, pauses = iter(range(9)), []

    def tags() -> list[str]:
        if next(attempts) < failures:
            raise subprocess.CalledProcessError(128, "git")
        return ["1.1"]

    monkeypatch.setattr(release, "remote_tags", tags)
    monkeypatch.setattr(release.time, "sleep", pauses.append)
    assert release.main() == code
    assert pauses == list(release.PAUSES[:failures])


MODEL = b"<model><mount>/x</mount></model>"


def _plugins() -> sync.Files:
    path = "{}/src/opnsense/mvc/app/models/OPNsense/{}/General.xml"
    return {path.format(name, number): MODEL for number, name in enumerate(sync.PLUGINS)}


def test_models_of_core_and_plugins_are_collected() -> None:
    core = {
        "src/opnsense/mvc/app/models/OPNsense/Core/Hasync.xml": MODEL,
        "src/opnsense/mvc/app/models/OPNsense/Core/ACL/ACL.xml": b"<acl/>",
        "src/opnsense/mvc/app/models/OPNsense/Core/other.xml": b"<menu/>",
    }
    plugins = _plugins() | {
        "net/none/src/opnsense/mvc/app/models/OPNsense/None/General.xml": MODEL,
    }
    names = sync.collect_models(core, plugins)
    assert set(names) == {
        "Core/Hasync.xml",
        *(f"{number}/General.xml" for number in range(len(sync.PLUGINS))),
    }


def test_missing_plugin_is_an_error() -> None:
    with pytest.raises(sync.SyncError, match="no models found for plugin databases/redis"):
        sync.collect_models({}, {})


def test_incomplete_source_leaves_the_reference_alone(tmp_path) -> None:
    (tmp_path / "VERSION").write_text("1.0\n")
    with pytest.raises(sync.SyncError, match=r"missing in opnsense/core 2\.0: "):
        sync.write_reference("2.0", {}, _plugins(), {}, tmp_path)
    assert (tmp_path / "VERSION").read_text() == "1.0\n"


def test_checkout_of_another_version_is_refused(tmp_path) -> None:
    with pytest.raises(sync.SyncError, match=r"is not a checkout of tag 26\.7\.11"):
        sync.read_checkout(tmp_path, "26.7.11")


def test_values_are_extracted_from_php() -> None:
    hooks = b"""
function dns_xmlrpc_sync()
{
    $result[] = ['description' => 'X', 'section' => 'a', 'id' => 'dnsresolver'];
    $result[] = array('id' => 'aliases');
}
function other()
{
    return ['id' => 'nothing'];
}
"""
    assert sync.ha_sync_items({"x.inc": hooks}) == ["aliases", "dnsresolver"]
    assert sync.port_names("$wellknownservices = [\n 'http' => 80,\n];\n'x' => 1") == {"http": 80}


def test_account_names() -> None:
    passwd = b"# comment\nroot:*:0:0::0:0:x:/root:/bin/sh\noperator:*:2:5::0:0:x:/:/x\n"
    assert sync.accounts(passwd) == ["operator"]


def test_wireless_regulations() -> None:
    table = b"""<regulatory-data>
<regulatory-domains><rd id="none"/><rd id="etsi"/></regulatory-domains>
<country-codes><country id="KZ"><rd ref="none"/></country>
<country id="DE"><rd ref="etsi"/></country></country-codes>
</regulatory-data>"""
    assert sync.wireless_countries(table) == {"DE": "etsi", "KZ": "none"}
    assert sync.wireless_domains(table) == ["etsi", "none"]


def test_dhcp_options() -> None:
    table = b"Tag,Name\n0,Pad\n6,Domain Server\n224-226,Unassigned\n255,End\n"
    assert sync.dhcp_options(table, with_unassigned=True) == ["6", "224", "225", "226"]
    assert sync.dhcp_options(table, with_unassigned=False) == ["6"]
