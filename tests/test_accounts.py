"""Users and groups: a mistake here locks people out or lets them in."""

import bcrypt
import pytest

from .support import errors, generate, warnings

KEY = "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIAABAgMEBQYHCAkKCwwNDg8QERITFBUWFxgZGhscHR4f a@b"
ROOT = "{name: root, password: $6$salt$hash}"


def _users(*users: str, groups: str = "") -> str:
    return f"system: {{users: [{', '.join((ROOT, *users))}]{groups}}}"


def test_plain_passwords_are_hashed_reproducibly() -> None:
    first, second = (
        generate(_users("{name: anna, password: secret}")).findtext("system/user[2]/password")
        for _ in range(2)
    )
    assert first == second
    assert first is not None and first.startswith("$2y$11$")
    assert bcrypt.checkpw(b"secret", first.encode())


def test_same_password_gets_different_hashes() -> None:
    root = generate(_users("{name: a1, password: secret}", "{name: a2, password: secret}"))
    hashes = [node.text for node in root.findall("system/user/password")]
    assert len(set(hashes)) == 3


@pytest.mark.parametrize("value", ["$2y$10$abc", "$6$salt$hash", "$argon2id$v=19$x"])
def test_hashes_are_kept(value: str) -> None:
    root = generate(_users(f"{{name: anna, password: {value}}}"))
    assert root.findtext("system/user[2]/password") == value


def test_account_with_a_key_only_cannot_use_a_password() -> None:
    """auth.inc skips accounts with an empty password, '*' matches none."""
    root = generate(_users(f"{{name: anna, authorized_keys: ['{KEY}']}}"))
    assert root.findtext("system/user[2]/password") == "*"


def test_root_and_admins_are_built_in() -> None:
    root = generate()
    assert root.findtext("system/user/uid") == "0"
    assert root.findtext("system/user/scope") == "system"
    group = root.find("system/group")
    assert group is not None
    values = [group.findtext(tag) for tag in ("name", "gid", "scope", "priv", "member")]
    assert values == ["admins", "1999", "system", "page-all", "0"]


def test_members_are_stored_as_numbers() -> None:
    groups = ", groups: [{name: admins, priv: [page-all], members: [root, anna]}]"
    root = generate(_users("{name: anna, password: x}", groups=groups))
    assert root.findtext("system/user[2]/uid") == "2000"
    assert root.findtext("system/group/member") == "0,2000"


@pytest.mark.parametrize(
    ("extra", "message"),
    [
        (_users("{name: anna}"), "users[1].name: needs a password, authorized_keys or both"),
        ("system: {users: [{name: anna, password: x}]}", "the user 'root' has to be defined"),
        (_users("{name: operator, password: x, shell: /bin/sh}"), "'operator' belongs to FreeBSD"),
        (_users("{name: unbound, password: x, shell: /bin/sh}"), "'unbound' belongs to FreeBSD"),
        (_users("{name: anna, password: x, uid: 1001}"), "has to be between 2000 and 65000"),
        (_users("{name: anna, password: x}", "{name: anna, password: x}"), "users[1].name"),
        (_users("{name: a, password: x, uid: 0}"), "uid: 0 is used twice"),
        (_users(groups=", groups: [{name: wheel}]"), "groups[0].name: 'wheel' belongs to FreeBSD"),
        (_users(groups=", groups: [{name: ops, members: [nobody]}]"), "unknown user 'nobody'"),
        (_users(groups=", groups: [{name: ops, priv: [page-al]}]"), "did you mean 'page-all'"),
    ],
)
def test_accounts_that_would_not_work(extra: str, message: str) -> None:
    assert any(message in error for error in errors(extra)), errors(extra)


def test_system_names_are_fine_without_a_local_account() -> None:
    assert errors(_users("{name: operator, password: x}")) == []


@pytest.mark.parametrize(
    ("user", "group", "message"),
    [
        ("shell: /bin/sh", "", "requires membership in a group with the privilege 'page-all'"),
        ("", "anna", "ignored without a 'shell' like /bin/sh"),
        ("shell: /bin/sh", "anna", ""),
    ],
)
def test_ssh_keys_that_have_no_effect(user: str, group: str, message: str) -> None:
    members = f"[root, {group}]" if group else "[root]"
    found = warnings(f"""
        system:
          ssh: {{enabled: true}}
          users:
            - {ROOT}
            - {{name: anna, authorized_keys: ['{KEY}'], {user}}}
          groups: [{{name: admins, priv: [page-all], members: {members}}}]
    """)
    assert [message in warning for warning in found] == ([True] if message else [])


def test_the_console_asks_for_a_password() -> None:
    """Without the element getty logs root in, system.inc:1299."""
    assert generate().find("system/disableconsolemenu") is not None
    root = generate("system: {disableconsolemenu: false}")
    assert root.find("system/disableconsolemenu") is None


def test_ssh_defaults_to_keys_only() -> None:
    ssh = generate("system: {ssh: {enabled: true}}").find("system/ssh")
    assert ssh is not None
    assert {str(node.tag): node.text for node in ssh} == {"enabled": "enabled", "noauto": "1"}
    ssh = generate("system: {ssh: {enabled: true, passwordauth: true}}").find("system/ssh")
    assert ssh is not None and ssh.findtext("passwordauth") == "1"
