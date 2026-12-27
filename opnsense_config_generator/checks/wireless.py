"""Wi-Fi: interfaces_wlan_configure() in interfaces.inc and the programs it starts."""

import re
from collections import Counter
from collections.abc import Iterator

from ..document import Document, Item
from ..errors import Issue

# Wlan.php: taken from the entry with use_common for every entry of the adapter
COMMON = (
    "channel",
    "diversity",
    "protmode",
    "regcountry",
    "regdomain",
    "reglocation",
    "rxantenna",
    "standard",
    "txantenna",
    "txpower",
)


def check(document: Document) -> Iterator[Issue]:
    clones = document.items("Interfaces/Wlan", "clone")
    common = Counter(clone["if"] for clone in clones if clone.on("use_common"))
    names = Counter(clone["cloneif"] for clone in clones)
    for clone in clones:
        adapter, name = clone["if"], clone["cloneif"]
        if common[adapter] != 1:
            message = f"exactly one entry for '{adapter}' has to set this"
            yield clone.issue("use_common", message)
        # interfaces_wlan_base() cuts the name of the adapter out of the name of the device
        if not re.fullmatch(rf"{re.escape(adapter)}_wlan[0-9]+", name) or len(name) > 15:
            message = f"'{name}' has to look like '{adapter}_wlan1', with at most 15 characters"
            yield clone.issue("cloneif", message)
        elif names[name] > 1:
            yield clone.issue("cloneif", f"'{name}' is used by two entries")
        yield from _ssid(clone)
        yield from _encryption(clone)
    for interface in document.items("Legacy/Interfaces", "interface"):
        if interface["if"] in common:
            message = f"'{interface['if']}' is only the adapter, use the 'cloneif' of its entry"
            yield interface.issue("if", message)


def _ssid(clone: Item) -> Iterator[Issue]:
    ssid = clone["ssid"]
    if not ssid and (clone["mode"] != "bss" or clone.on("wpa.enable")):
        yield clone.issue("ssid", "is required, only an open network can be joined without it")
    elif len(ssid.encode()) > 32:
        yield clone.issue("ssid", "must not be longer than 32 bytes")
    elif re.match(r"0[xX]|[0-9]:.", ssid):  # get_string() and set80211ssid() in ifieee80211.c
        yield clone.issue("ssid", f"ifconfig gives '{ssid[:2]}' at the start a special meaning")


def _encryption(clone: Item) -> Iterator[Issue]:
    """Settings that would leave the network open or keep the daemon from starting."""
    keys = clone["wep.keys"].split("\n")
    if clone.on("wep.enable"):
        if not clone["wep.keys"]:
            yield clone.issue("wep.keys", "is required, the network would be open without a key")
        elif len(keys) > 4:
            yield clone.issue("wep.keys", "at most four keys are possible")
    if not clone.on("wpa.enable"):
        return
    if clone["mode"] == "adhoc":
        message = "is not applied in the mode 'adhoc', the network would be open"
        yield clone.issue("wpa.enable", message)
        return
    # a client that allows both only gets the passphrase
    methods = clone["wpa.wpa_key_mgmt"].split()
    if "WPA-PSK" in methods:
        if not 8 <= len(clone["wpa.passphrase"].encode()) <= 63:
            yield clone.issue("wpa.passphrase", "has to have 8 to 63 characters")
    elif clone["mode"] == "bss":
        yield from _client_login(clone)
    if "WPA-EAP" in methods and clone["mode"] == "hostap":
        if not clone.on("wpa.ieee8021x"):
            yield clone.issue("wpa.ieee8021x", "is required for WPA-EAP on an access point")
        for field in ("auth_server_addr", "auth_server_shared_secret"):
            if not clone[field]:
                yield clone.issue(field, "is required for WPA-EAP on an access point")


def _client_login(clone: Item) -> Iterator[Issue]:
    method = clone["wpa.wpa_eap_method"]
    if not clone["wpa.identity"]:
        yield clone.issue("wpa.identity", f"is required for {method}")
    field = "wpa.wpa_eap_cltcertref" if method == "TLS" else "wpa.passphrase"
    if not clone[field]:
        yield clone.issue(field, f"is required for {method}")
