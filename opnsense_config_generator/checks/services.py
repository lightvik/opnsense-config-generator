"""Monit, remote logging and NetFlow."""

import re
from collections import Counter
from collections.abc import Iterator

from ..document import Document, Item
from ..errors import Issue
from ..reference import option_map
from ..values import family

_LINK_UP = re.compile(r"(?i)^(the )?link ((is|was) )?up\b")
_LINK_DOWN = re.compile(r"(?i)^((the )?link ((is|was) )?down|failed (the )?link)\b")
_PATH_REQUIRED = ("file", "fifo", "filesystem", "directory", "custom")


def check(document: Document) -> Iterator[Issue]:
    yield from _monit(document)
    for target in document.items("Syslog/Syslog", "destinations.destination"):
        transport, found = target["transport"], family(target["hostname"])
        wanted = {"4": "inet", "6": "inet6"}.get(transport[-1:], found)
        if found and found != wanted:
            yield target.issue("transport", f"does not match '{target['hostname']}'")
        if transport.startswith("tls") and not target["certificate"]:
            yield target.issue("certificate", f"is required for transport '{transport}'")
    netflow = document["Diagnostics/Netflow"]
    for name in netflow.parts("capture.egress_only"):
        if name not in netflow.parts("capture.interfaces"):
            yield netflow.issue("capture.egress_only", f"'{name}' is not in 'interfaces'")


def condition_type(condition: str) -> str:
    """Monit::getTestType(): the longest operand the condition starts with decides."""
    text = " ".join(condition.split())
    if _LINK_UP.match(text) or _LINK_DOWN.match(text):
        return "NetworkInterface"
    best, found = "", "Custom"
    for kind, operands in option_map("monit_conditions").items():
        for operand in operands:
            if text.startswith(operand) and len(operand) > len(best):
                best, found = operand, kind
    if best == "memory usage":
        return "SystemResource" if re.search(r"\s(percent|%)|%\s*$", text) else "ProcessResource"
    return found


def _monit(document: Document) -> Iterator[Issue]:
    tests = {test.key: test for test in document.items("Monit/Monit", "test")}
    for alert in document.items("Monit/Monit", "alert"):
        if alert.on("noton") and not alert["events"]:
            yield alert.issue("events", "is required for 'noton'")
    for test in tests.values():
        expected = condition_type(test["condition"])
        if test["type"] != expected:
            yield test.issue("type", f"the condition is of type '{expected}'")
    services = document.items("Monit/Monit", "service")
    names = Counter(service["name"] for service in services)
    for service in services:
        if names[service["name"]] > 1:
            yield service.issue("name", f"'{service['name']}' is used twice")
        yield from _monit_service(service)
        used = [tests[key] for key in service.parts("tests")]
        allowed = option_map("monit_service_tests").get(service["type"], ())
        for test in used:
            if allowed and test["type"] not in allowed:
                message = f"test '{test['name']}' ({test['type']}) does not fit service type"
                yield service.issue("tests", f"{message} '{service['type']}'")
        conditions = [" ".join(test["condition"].split()) for test in used]
        if any(map(_LINK_UP.match, conditions)) and any(map(_LINK_DOWN.match, conditions)):
            yield service.issue("tests", "'link up' and 'link down' cannot be combined")


def _monit_service(service: Item) -> Iterator[Issue]:
    kind = service["type"]
    if kind == "process" and not (service["pidfile"] or service["match"]):
        yield service.issue("pidfile", "a process needs pidfile or match")
    if kind == "host" and not service["address"]:
        yield service.issue("address", "is required for type 'host'")
    if kind == "network" and not (service["address"] or service["interface"]):
        yield service.issue("interface", "a network check needs interface or address")
    if kind in _PATH_REQUIRED and not service["path"]:
        yield service.issue("path", f"is required for type '{kind}'")
    if service.on("invertpolltime") and (
        not service["polltime"] or "cycles" in service["polltime"].lower()
    ):
        yield service.issue("polltime", "invertpolltime needs a cron-style polltime")
