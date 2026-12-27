"""Checks for the primitive value formats OPNsense uses.

They mirror OPNsense/Firewall/Util.php and PHP's filter_var(), which decide whether the running
system accepts a value.
"""

import difflib
import functools
import ipaddress
import re
from collections.abc import Iterable

type Address = ipaddress.IPv4Address | ipaddress.IPv6Address
type Network = ipaddress.IPv4Network | ipaddress.IPv6Network

_LABEL = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?")
_DOMAIN_LABEL = r"(?!-)[A-Za-z0-9_-]{1,63}(?<!-)"
_DOMAIN = re.compile(rf"(?=.{{1,255}}$)(?:{_DOMAIN_LABEL}\.)*{_DOMAIN_LABEL}\.?")


def parse_address(text: str) -> Address | None:
    if "%" in text:
        return None
    try:
        return ipaddress.ip_address(text)
    except ValueError:
        return None


def parse_network(text: str) -> Network | None:
    """An address with a prefix length; host bits may be set."""
    address, slash, prefix = text.partition("/")
    if not slash or not prefix.isdigit() or parse_address(address) is None:
        return None
    try:
        return ipaddress.ip_network(text, strict=False)
    except ValueError:
        return None


def family(text: str) -> str:
    """'inet' or 'inet6' for an address or network, '' for anything else."""
    parsed = parse_address(text) or parse_network(text)
    return "" if parsed is None else "inet" if parsed.version == 4 else "inet6"


def is_wildcard(text: str) -> bool:
    """Network with a wildcard mask, 192.0.2.1/0.0.0.255."""
    address, slash, mask = text.partition("/")
    left, right = parse_address(address), parse_address(mask)
    return bool(slash and left and right and left.version == right.version)


def is_address_range(text: str) -> bool:
    first, dash, last = text.partition("-")
    return bool(dash and parse_address(first) and parse_address(last))


def is_hostname(text: str) -> bool:
    """filter_var(FILTER_VALIDATE_DOMAIN, FILTER_FLAG_HOSTNAME)."""
    name = text.removesuffix(".")
    return 0 < len(name) <= 253 and all(_LABEL.fullmatch(part) for part in name.split("."))


def is_domain(text: str) -> bool:
    """Util::isDomain(): like a host name, but underscores are allowed."""
    return _DOMAIN.fullmatch(text) is not None and not re.fullmatch(r"[0-9.]+", text)


def is_url(text: str) -> bool:
    return re.fullmatch(r"[a-z][a-z0-9+.-]*://[^\s/]+\S*", text, re.IGNORECASE) is not None


def is_number(text: str, low: int, high: int) -> bool:
    """str.isdigit() would also accept digits like '²', which int() does not."""
    return text.isascii() and text.isdigit() and low <= int(text) <= high


def is_port(text: str) -> bool:
    return is_number(text, 1, 65535)


def is_port_range(text: str, separator: str = "-") -> bool:
    first, dash, last = text.partition(separator)
    return bool(dash) and is_port(first) and is_port(last) and int(first) < int(last)


@functools.cache
def _translate(mask: str) -> re.Pattern[str]:
    """PCRE as written in the models ('/^x$/ui') to Python."""
    body, _, modifiers = mask.strip()[1:].rpartition(mask.strip()[0])
    body = re.sub(r"\\x\{([0-9A-Fa-f]+)\}", lambda hit: re.escape(chr(int(hit[1], 16))), body)
    body = body.replace(r"\z", r"\Z").replace(r"\/", "/")
    if "D" in modifiers and body.endswith("$"):
        body = body[:-1] + r"\Z"
    flags = re.IGNORECASE if "i" in modifiers else 0
    return re.compile(body, flags | (re.DOTALL if "s" in modifiers else 0))


def contains_mask(mask: str, text: str) -> bool:
    """Like preg_match(), which is content with a part of the value."""
    return _translate(mask).search(text) is not None


def matches_mask(mask: str, text: str) -> bool:
    """Like Phalcon's Regex validator, the first match has to be the whole value."""
    hit = _translate(mask).search(text)
    return hit is not None and hit.group(0) == text


def suggest(value: str, choices: Iterable[str]) -> str:
    """'; did you mean ...' or, for short lists, all the choices."""
    known = [choice for choice in choices if choice]
    close = difflib.get_close_matches(value, known, n=1, cutoff=0.75)
    if close:
        return f"; did you mean '{close[0]}'?"
    if not known:
        return "; none are defined"
    if len(known) <= 15:
        return f"; expected one of: {', '.join(known)}"
    return ""
