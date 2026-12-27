"""Rules that involve more than one field.

They follow the performValidation() methods of the OPNsense models: whatever OPNsense would refuse
to save is an error here. advice.py adds warnings for combinations that are valid but do nothing.
"""

from collections.abc import Callable, Iterator

from ..document import Document
from ..errors import Issue
from . import (
    advice,
    constraints,
    dhcp,
    dns,
    firewall,
    interfaces,
    routing,
    services,
    system,
    vpn,
    wireless,
)

type Check = Callable[[Document], Iterator[Issue]]

CHECKS: tuple[Check, ...] = (
    constraints.check,
    system.check,
    interfaces.check,
    wireless.check,
    routing.check,
    firewall.check,
    dns.check,
    dhcp.check,
    vpn.check,
    services.check,
)


def check(document: Document) -> tuple[list[Issue], list[Issue]]:
    """Errors and warnings of a document whose references have been resolved."""
    errors = [issue for function in CHECKS for issue in function(document)]
    return errors, list(advice.check(document))
