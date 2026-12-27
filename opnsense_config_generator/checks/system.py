"""System settings, accounts and what the legacy pages validate themselves."""

import re
from collections import Counter
from collections.abc import Iterator

from ..document import Document, Item
from ..errors import Issue
from ..reference import option_list

_LDAP = ("host", "ldap_urltype", "ldap_protver", "ldap_scope", "ldap_attr_user", "ldap_authcn")
# system_authservers.php, without the ports: they have working defaults
_REQUIRED = {
    "radius": ("host", "radius_secret", "radius_protocol"),
    "ldap": _LDAP,
    "ldap-totp": _LDAP,
}


def check(document: Document) -> Iterator[Issue]:
    yield from _firewall_settings(document["Legacy/System"])
    yield from _accounts(document)
    servers = document.items("Legacy/AuthServer", "authserver")
    schedules = document.items("Legacy/Schedules", "schedule")
    for entries in (servers, schedules):
        names = Counter(entry["name"] for entry in entries)
        for entry in entries:
            if names[entry["name"]] > 1:
                yield entry.issue("name", f"'{entry['name']}' is used twice")
    for server in servers:
        yield from _auth_server(server)
    for schedule in schedules:
        yield from _schedule(schedule)
    yield from _trust(document["Trust/General"])
    firmware = document["Core/Firmware"]
    pattern = r"(?i)|local|[a-z0-9]{8}(-[a-z0-9]{4}){3}-[a-z0-9]{12}"
    if not re.fullmatch(pattern, firmware["subscription"]):
        yield firmware.issue("subscription", "is no subscription key")


def _firewall_settings(system: Item) -> Iterator[Issue]:
    if system.filled("adaptivestart") != system.filled("adaptiveend"):
        yield system.issue("adaptivestart", "adaptivestart and adaptiveend belong together")
    if system["syncookies"] == "adaptive":
        start, end = system["syncookies_adaptstart"], system["syncookies_adaptend"]
        if not (start and end):
            yield system.issue("syncookies", "'adaptive' needs a start and an end value")
        elif int(start) < int(end):
            yield system.issue("syncookies_adaptstart", "has to be higher than the end value")


def _accounts(document: Document) -> Iterator[Issue]:
    """auth.inc leaves every account alone that has a system name or a number below 2000."""
    for model, path, number, builtin in (
        ("Auth/User", "user", "uid", "root"),
        ("Auth/Group", "group", "gid", "admins"),
    ):
        entries = document.items(model, path)
        numbers = Counter(entry[number] for entry in entries)
        reserved = option_list(f"system_{path}s")
        for entry in entries:
            name, own = entry["name"], entry[number]
            if numbers[own] > 1:
                yield entry.issue(number, f"{own} is used twice")
            if name == builtin:
                continue
            local = path == "group" or entry["shell"]  # others only exist inside OPNsense
            if local and (name in reserved or name.startswith("_")):
                message = f"'{name}' belongs to FreeBSD or one of its packages, use another name"
                yield entry.issue("name", message)
            if not 2000 <= int(own) <= 65000:
                yield entry.issue(number, "has to be between 2000 and 65000")


def _auth_server(server: Item) -> Iterator[Issue]:
    for create, groups in (
        ("sync_create_local_users", ("sync_default_groups", "sync_memberof")),
        ("ldap_sync_create_local_users", ("ldap_sync_default_groups", "ldap_sync_memberof")),
    ):
        if server.on(create) and not any(server.filled(field) for field in groups):
            names = " or ".join(server.label(field) for field in groups)
            yield server.issue(create, f"requires {names}, the new users would have no groups")
    for field in _REQUIRED.get(server["type"], ()):
        if not server[field]:
            yield server.issue(field, f"is required for type '{server['type']}'")


def _schedule(schedule: Item) -> Iterator[Issue]:
    if not schedule.items("timerange"):
        yield schedule.issue("timerange", "at least one time range is required")
    for entry in schedule.items("timerange"):
        if len(entry.parts("month")) != len(entry.parts("day")):
            yield entry.issue("month", "month and day need the same number of values")
        elif bool(entry["position"]) == bool(entry["day"]):
            yield entry.issue("position", "set either position or month and day")


def _trust(settings: Item) -> Iterator[Issue]:
    fields = (
        "CipherString",
        "Ciphersuites",
        "groups",
        "MinProtocol",
        "MinProtocol_DTLS",
        "SignatureAlgorithms",
    )
    if settings.on("enable_config_constraints") and not any(settings[name] for name in fields):
        yield settings.issue("enable_config_constraints", "requires at least one of the limits")
