"""Turns YAML values into the text OPNsense stores for a model field.

Every OPNsense field type (OPNsense/*/FieldTypes) used by the supported sections has a checker here.
Checkers see one item at a time; lists are split and joined by parse(). References to other objects
are resolved later, in references.py, once the whole document is known.
"""

import base64
import binascii
import json
import re
from collections.abc import Callable

from .reference import FieldSpec, option_list, option_map, port_names, wireless_countries
from .values import (
    is_address_range,
    is_domain,
    is_hostname,
    is_port,
    is_port_range,
    is_url,
    matches_mask,
    parse_address,
    parse_network,
    suggest,
)

type Checker = Callable[[FieldSpec, str], str]

# BaseListField descendants take several values when 'Multiple' is set, BaseSetField ones 'AsList'
_SET_TYPES = {
    "NetworkField",
    "AddressField",
    "HostnameField",
    "IPPortField",
    "MacAddressField",
    "Dnsmasq.HostnameField",
    "Dnsmasq.RangeAddressField",
    "Dnsmasq.DomainIPField",
}
_ALWAYS_LISTS = {
    "CSVListField": ",",
    "IntegerListField": ",",
    "PluginListField": ",",
    "IPsec.IKEAddressField": ",",
    "OpenVPN.RemoteHostField": ",",
    "Kea.KeaClasslessStaticRouteField": ",",
    "Firewall.AliasContentField": "\n",
    "Auth.ApiKeyField": "\n",
    "Auth.StoreB64Field": "\n",
    "WepKeyField": "\n",
    "Kea.KeaPoolsField": "\n",
    "Interfaces.Dhcp4SendOptionsField": "\n",
    "Interfaces.Dhcp6SendOptionsField": "\n",
    "Interfaces.Dhcp4RequestOptionsField": "\n",
    "Interfaces.Dhcp6RequestOptionsField": "\n",
}


def separator(spec: FieldSpec) -> str:
    """Item separator of a list field, '' when the field holds a single value."""
    if spec.flag("Repeat") or spec.flag("Numbered"):
        return "\n"
    if spec.type in _ALWAYS_LISTS:
        return _ALWAYS_LISTS[spec.type]
    if spec.text("Separator"):  # only used by legacy_models/
        return {"space": " ", "colon": ":", "newline": "\n"}[spec.text("Separator")]
    if spec.type in _SET_TYPES:
        return (spec.text("FieldSeparator") or ",") if spec.flag("AsList") else ""
    return "," if spec.flag("Multiple") else ""


def options(spec: FieldSpec) -> tuple[str, ...]:
    """Every accepted value, or () when the list is open or depends on the configuration."""
    if spec.type == "JsonKeyValueStoreField":
        action = spec.text("ConfigdPopulateAct")
        if " list dhcp_options" in action:  # their <OptionValues> are placeholders
            return option_list(action.split()[-1])
        if action == "system ha options":
            return option_list("ha_sync_items")
        if action == "system list locales":
            return option_list("locales")
        if action == "interface wlan regdomain domain":
            return option_list("wireless_domains")
        if action == "interface wlan regdomain country":
            return tuple(wireless_countries())
    if spec.type == "DynDNS.ServiceField":  # which half applies depends on the backend
        return tuple(sorted({*spec.options, *option_list("dyndns_services")}))
    if spec.type == "DynDNS.CheckipField":
        return tuple(dict.fromkeys((*spec.options, "if", "if6")))
    if spec.options:
        return tuple(spec.options)
    if spec.type == "Auth.PrivField":
        return option_list("privileges")
    if spec.type == "TimezoneField":
        return option_list("timezones")
    if spec.type == "CountryField":
        return option_list("countries")
    if spec.type == "IPsec.IPsecProposalField":
        return option_map("ipsec_proposals")[spec.text("Phase")]
    if spec.type == "IPsec.CharonLogLevelField":
        return ("-1", "0", "1", "2", "3", "4")
    if spec.type == "Firewall.TosField":
        assured = [f"af{group}{drop}" for group in range(1, 5) for drop in range(1, 4)]
        named = ("lowdelay", "critical", "inetcontrol", "netcontrol", "throughput", "reliability")
        return (*named, "ef", *assured, *(f"cs{number}" for number in range(8)))
    if spec.type == "ProtocolField":
        case = str.lower if spec.text("ChangeCase").upper() == "LOWER" else str.upper
        extra = spec.props.get("AddOptions", {})
        assert isinstance(extra, dict)
        names = (*option_list("protocols"), *(key for key in extra if key.lower() != "any"))
        return ("any", *(case(name) for name in names))
    return ()


def parse(spec: FieldSpec, raw: object) -> str:
    """YAML value to config.xml text; ValueError tells the user what is wrong with it."""
    if spec.type in ("BooleanField", "PresenceField"):
        return _boolean(raw)
    if spec.type == "JsonField":
        return base64.b64encode(json.dumps(raw, separators=(",", ":")).encode()).decode()
    split = separator(spec)
    if isinstance(raw, list):
        if not split:
            raise ValueError("expected a single value, not a list")
        items = [_text(spec, item) for item in raw]
    else:
        text = _text(spec, raw)
        items = [part.strip() for part in text.split(split)] if split and text else [text]
    values = [_check(spec, item) for item in items if item != ""]
    if not values and spec.required:
        raise ValueError("must not be empty")
    if spec.type == "NetworkField" and "any" in values and len(values) > 1:
        raise ValueError("'any' cannot be combined with other entries")
    if spec.type == "Auth.StoreB64Field":
        return base64.b64encode("\n".join(values).encode()).decode() if values else ""
    value = split.join(values)
    if spec.type == "CSVListField" and spec.text("Mask") and not spec.flag("MaskPerItem") and value:
        _mask(spec, value)
    return value


def _boolean(raw: object) -> str:
    text = str(raw).lower()
    if text in ("true", "yes", "on", "1"):
        return "1"
    if text in ("false", "no", "off", "0"):
        return "0"
    raise ValueError("expected true or false")


# what XML 1.0 cannot store, not even as a character reference
_NOT_IN_XML = re.compile(r"[\0-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]")


def _text(spec: FieldSpec, raw: object) -> str:
    if raw is None:
        return ""
    if isinstance(raw, bool):
        text = "1" if raw else "0"
        if text in options(spec):
            return text
        raise ValueError(f'expected text; quote it if you mean the word: "{str(raw).lower()}"')
    if isinstance(raw, str | int | float):
        text = str(raw)
        if bad := _NOT_IN_XML.search(text):
            raise ValueError(f"must not contain the control character U+{ord(bad[0]):04X}")
        return text
    raise ValueError("expected plain values" if separator(spec) else "expected a single value")


def _check(spec: FieldSpec, text: str) -> str:
    try:
        return _CHECKERS.get(spec.type, _pass)(spec, text)
    except ValueError as error:
        hint = " ".join(spec.text("ValidationMessage").split())
        if hint and "%s" not in hint and hint.rstrip(".") not in str(error):
            raise ValueError(f"{error} ({hint})") from None
        raise


def _pass(spec: FieldSpec, text: str) -> str:
    return text


def _mask(spec: FieldSpec, text: str) -> None:
    if not matches_mask(spec.text("Mask"), text):
        secret = re.search(r"pass|secret|key|psk|prv", spec.name, re.IGNORECASE)
        raise ValueError(f"{'the value' if secret else repr(text)} has an invalid format")


def _string(spec: FieldSpec, text: str) -> str:
    strict = spec.type == "StrictTextField"
    single_line = strict or spec.type == "DescriptionField"
    if not spec.flag("AllowSpaces", default=not strict) and re.search(r"[ \t]", text):
        raise ValueError("must not contain spaces")
    if not spec.flag("AllowNewlines", default=not single_line) and re.search(r"[\r\n]", text):
        raise ValueError("must be a single line")
    if spec.type == "DescriptionField" and len(text.encode()) > 255:
        raise ValueError("must not be longer than 255 bytes")
    if spec.text("Mask"):
        _mask(spec, text)
    if spec.text("pattern") and not matches_mask(spec.text("pattern"), text):
        raise ValueError(f"{text!r} has an invalid format")
    return text


def _option(spec: FieldSpec, text: str) -> str:
    known = options(spec)
    if known and text not in known:
        # tolerate only a different case, everything else is a mistake worth reporting
        same = [option for option in known if option.lower() == text.lower()]
        if len(same) != 1:
            raise ValueError(f"'{text}' is not a valid choice{suggest(text, known)}")
        return same[0]
    return text


def _integer(spec: FieldSpec, text: str) -> str:
    if not re.fullmatch(r"-?[0-9]+", text):
        raise ValueError(f"'{text}' is not an integer")
    return _limits(spec, str(int(text)), int(text))


def _number(spec: FieldSpec, text: str) -> str:
    if not re.fullmatch(r"-?[0-9]+(\.[0-9]+)?", text):
        raise ValueError(f"'{text}' is not a number")
    return _limits(spec, text, float(text))


def limits(spec: FieldSpec) -> tuple[str, str]:
    """Smallest and largest accepted number, '' where there is no limit."""
    first = "1" if spec.type == "AutoNumberField" else ""  # default of AutoNumberField.php
    # some plugins misspell the property; OPNsense ignores it, the service does not
    low = spec.text("MinimumValue") or spec.text("minValue") or spec.text("minimum")
    return low or first, spec.text("MaximumValue") or spec.text("maximum")


def _limits(spec: FieldSpec, text: str, value: float) -> str:
    low, high = limits(spec)
    if (low and value < float(low)) or (high and value > float(high)):
        raise ValueError(f"{text} is out of range ({low or 'any'}..{high or 'any'})")
    return text


def _network(spec: FieldSpec, text: str) -> str:
    text = text.lower()
    if text == "any" and spec.flag("WildcardEnabled", True) and not spec.flag("NetMaskRequired"):
        return text
    wanted = spec.text("AddressFamily").lower()
    network, address = parse_network(text), parse_address(text)
    if network is not None:
        if not spec.flag("NetMaskAllowed", default=True):
            raise ValueError(f"'{text}': expected an address without a prefix length")
        if spec.flag("Strict") and str(network.network_address) != str(
            parse_address(text.partition("/")[0])
        ):
            raise ValueError(f"'{text}' has host bits set, did you mean '{network}'?")
    elif address is None:
        raise ValueError(f"'{text}' is not a valid IP address or network")
    elif spec.flag("NetMaskRequired"):
        raise ValueError(f"'{text}': a prefix length is required")
    version = (network or address).version  # type: ignore[union-attr]
    if wanted and version != {"ipv4": 4, "ipv6": 6}[wanted]:
        raise ValueError(f"'{text}': expected an {wanted.replace('ip', 'IP')} address")
    return text


def _address(spec: FieldSpec, text: str) -> str:
    """For fields whose model accepts networks, although the service behind it does not."""
    if parse_address(text) is None:
        raise ValueError(f"'{text}' is not a valid IP address")
    return _network(spec, text)


def _interface_address(spec: FieldSpec, text: str) -> str:
    """config.xml keeps the address or, for everything that is not static, its type in one field."""
    if text.lower() in spec.options:
        return text.lower()
    if parse_address(text) is None:
        known = ", ".join(spec.options)
        raise ValueError(f"'{text}' is neither an IP address nor one of {known}")
    return _network(spec, text)


def _hostname(spec: FieldSpec, text: str) -> str:
    text = text.strip()
    name = text
    if parse_address(text):
        if spec.flag("IpAllowed", default=True):
            return text
        raise ValueError(f"'{text}': expected a host name, not an IP address")
    if spec.flag("FqdnWildcardAllowed") or spec.flag("IsWildcardAllowed"):
        name = name.removeprefix("*.")
    if spec.flag("ZoneRootAllowed"):
        name = name.removeprefix("@.")
        if name == "@":
            return text
    if name == "*" and spec.flag("HostWildcardAllowed"):
        return text
    if spec.flag("IsDNSName"):
        valid = 0 < len(name) <= 253 and not re.search(r"[\s/*]", name)
    else:
        valid = is_hostname(name)
    if not valid:
        raise ValueError(f"'{text}' is not a valid host or domain name")
    return text


def _dnsmasq_name(spec: FieldSpec, text: str) -> str:
    if text == "*" and spec.flag("IsWildcardAllowed"):
        return text
    labels = text.split(".") if spec.flag("IsDomain") else [text]
    valid = all(re.fullmatch(r"(?![_-])[A-Za-z0-9_-]{1,63}", label) for label in labels)
    if not valid or len(text) > 255:
        raise ValueError(f"'{text}' is not a valid name")
    return text


def _range_address(spec: FieldSpec, text: str) -> str:
    """Addresses such as '::100' are completed with the prefix of the constructor interface."""
    return text.lower() if text.startswith("::") and parse_address(text) else _network(spec, text)


def _port(spec: FieldSpec, text: str) -> str:
    lower = text.lower()
    if spec.flag("EnableWellKnown") and (lower == "any" or lower in port_names()):
        return lower
    if is_port(text) or (spec.flag("EnableRanges") and is_port_range(text)):
        return text
    if spec.flag("EnableAlias") and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", text):
        return text  # references.py makes sure that the alias exists
    example = " or a range like 1000-2000" if spec.flag("EnableRanges") else ""
    raise ValueError(f"'{text}' is not a valid port, expected 1-65535{example}")


def _address_port(spec: FieldSpec, text: str) -> str:
    host, _, port = text.rpartition(":")
    bare = host[1:-1] if host.startswith("[") and host.endswith("]") else host
    address = parse_address(bare)
    by_name = spec.flag("HostnameAllowed") and is_hostname(host)
    if not is_port(port) or (address is None and not by_name):
        raise ValueError(f"'{text}' is not a valid address:port combination")
    if address and address.version == 6 and bare == host:
        raise ValueError(f"'{text}': write IPv6 addresses in brackets, [2001:db8::1]:443")
    return text


def _csv_item(spec: FieldSpec, text: str) -> str:
    if spec.text("Mask") and spec.flag("MaskPerItem"):
        _mask(spec, text)
    return text


def _plugin(spec: FieldSpec, text: str) -> str:
    if not re.fullmatch(r"os-[a-zA-Z0-9_.+-]+", text):
        raise ValueError(f"'{text}' is not a plugin package name such as 'os-bind'")
    return text


def _uuid(spec: FieldSpec, text: str) -> str:
    if not re.fullmatch(r"[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}", text.lower()):
        raise ValueError(f"'{text}' is not a UUID")
    return text.lower()


def _mac(spec: FieldSpec, text: str) -> str:
    patterns = r"(?:[0-9a-f]{2}:){5}[0-9a-f]{2}|(?:[0-9a-f]{2}-){5}[0-9a-f]{2}"
    if not re.fullmatch(patterns, text, re.IGNORECASE):
        raise ValueError(f"'{text}' is not a valid MAC address")
    return text


def _url(spec: FieldSpec, text: str) -> str:
    if not is_url(text):
        raise ValueError(f"'{text}' is not a valid URL")
    return text


def _email(spec: FieldSpec, text: str) -> str:
    if not re.fullmatch(r"[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}", text, re.IGNORECASE):
        raise ValueError(f"'{text}' is not a valid email address")
    return text


def _base64(spec: FieldSpec, text: str) -> str:
    if spec.text("Mask"):
        _mask(spec, text)
    try:
        base64.b64decode(text.replace("\n", ""), validate=True)
    except (binascii.Error, ValueError):
        raise ValueError("is not valid Base64") from None
    return text


def _pem(spec: FieldSpec, text: str) -> str:
    """Certificates and keys are stored as Base64 of the PEM text."""
    if text.lstrip().startswith("-----BEGIN "):
        return base64.b64encode((text.strip() + "\n").encode()).decode()
    try:
        decoded = base64.b64decode("".join(text.split()), validate=True)
    except (binascii.Error, ValueError):
        decoded = b""
    if not decoded.lstrip().startswith(b"-----BEGIN "):
        raise ValueError("expected PEM text or its Base64 encoding")
    return "".join(text.split())


def _wep_key(spec: FieldSpec, text: str) -> str:
    if not re.fullmatch(
        r"0[xX]([0-9a-fA-F]{10}|[0-9a-fA-F]{26})|(?!0[xX])([ -~]{5}|[ -~]{13})", text
    ):
        raise ValueError("a WEP key has 5 or 13 characters, or 0x and 10 or 26 hexadecimal digits")
    return text


def _encoded_text(spec: FieldSpec, text: str) -> str:
    return base64.b64encode(text.encode()).decode()


def _ssh_key(spec: FieldSpec, text: str) -> str:
    """One line of authorized_keys; OPNsense keeps the whole file Base64 encoded."""
    known = re.search(r"\b(?:ssh-(?:ed25519|rsa)|ecdsa-sha2-\S+|sk-\S+@openssh\.com) (\S+)", text)
    if "PRIVATE KEY" in text or known is None:
        raise ValueError("expected OpenSSH public keys such as 'ssh-ed25519 AAAA... comment'")
    kind = known[0].split()[0].encode()
    try:
        blob = base64.b64decode(known[1], validate=True)
    except (binascii.Error, ValueError):
        blob = b""
    if not blob.startswith(len(kind).to_bytes(4, "big") + kind):
        raise ValueError(f"damaged public key '{text[:40]}...'")
    return text.strip()


def _api_key(spec: FieldSpec, text: str) -> str:
    if not re.fullmatch(r"[^|\s]+\|\$6\$[^|\s]+(\|[^|]*){0,2}", text):
        raise ValueError("expected '<key>|<SHA-512 crypt hash of the secret>'")
    return text


def _shell(spec: FieldSpec, text: str) -> str:
    action = spec.text("ConfigdPopulateAct")
    if action == "system list shells" and (not text.startswith("/") or "opnsense-" in text):
        raise ValueError(f"'{text}' is not a login shell from /etc/shells, e.g. /bin/sh")
    return _option(spec, text)


def _duid(spec: FieldSpec, text: str) -> str:
    parts = text.split(":")
    if not 6 <= len(parts) <= 254 or not all(re.fullmatch(r"[0-9a-fA-F]{1,2}", p) for p in parts):
        raise ValueError(f"'{text}' is not a valid DUID")
    return text


def _alias_name(spec: FieldSpec, text: str) -> str:
    if not re.fullmatch(r"[a-zA-Z]|(?:[_a-zA-Z][a-zA-Z0-9]|[a-zA-Z]_)[_a-zA-Z0-9]{0,29}", text):
        raise ValueError(
            f"'{text}': must start with a letter or a single underscore, be shorter than 32 "
            "characters and only contain letters, digits and underscores"
        )
    if text in _PF_KEYWORDS.split() or text in port_names() or text in option_list("protocols"):
        raise ValueError(f"'{text}' is a reserved word, protocol or service name")
    return text


def _group_name(spec: FieldSpec, text: str) -> str:
    if not re.fullmatch(r"(?![0-9])[a-zA-Z0-9_]{1,15}(?<![0-9])", text):
        raise ValueError(
            f"'{text}': up to 15 letters, digits and underscores, no digit at either end"
        )
    return text


def _exit_node(spec: FieldSpec, text: str) -> str:
    if parse_address(text) is None and not is_hostname(text):
        raise ValueError(f"'{text}' is neither an IP address nor the name of a machine")
    return text


def _user_name(spec: FieldSpec, text: str) -> str:
    if len(text) > 320 or re.search(r"[^a-zA-Z0-9.\-_@+]", text):
        raise ValueError(f"'{text}' contains invalid characters")
    return text


def _expires(spec: FieldSpec, text: str) -> str:
    if not re.fullmatch(r"(0[1-9]|1[0-2])/(0[1-9]|[12][0-9]|3[01])/[0-9]{4}", text):
        raise ValueError(f"'{text}': expected MM/DD/YYYY")
    return text


def _ike_address(spec: FieldSpec, text: str) -> str:
    if not (parse_address(text) or parse_network(text) or is_domain(text)):
        raise ValueError(f"'{text}' is not a valid address, network or host name")
    return text


def _pool(spec: FieldSpec, text: str) -> str:
    text = re.sub(r"\s*-\s*", "-", text)
    if not (is_address_range(text) or parse_network(text)):
        raise ValueError(f"'{text}' is not a valid range (192.0.2.10-192.0.2.20) or network")
    return text


def _link_local(spec: FieldSpec, text: str) -> str:
    address = parse_address(text)
    if address is None or address.version != 6 or not address.is_link_local:
        raise ValueError(f"'{text}' is no IPv6 link-local address")
    return text


def _virtual_address(spec: FieldSpec, text: str) -> str:
    if spec.name == "subnet_bits":
        return _integer(spec, text)
    if parse_address(text) is None:
        raise ValueError(f"'{text}' is no IP address")
    return text


def _route_pairs(spec: FieldSpec, text: str) -> str:
    parts = [part.strip() for part in text.split(",")]
    if len(parts) % 2 or not all(parse_address(part) for part in parts):
        raise ValueError(f"'{text}': expected pairs of destination,router addresses")
    return ",".join(parts)


def _classless_route(spec: FieldSpec, text: str) -> str:
    network, _, router = (part.strip() for part in text.partition("-"))
    address = parse_address(router)
    if parse_network(network) is None or address is None or address.version != 4:
        raise ValueError(f"'{text}': expected 192.0.2.0/24-192.0.2.1")
    return f"{network}-{router}"


def _dhcp_option(spec: FieldSpec, text: str) -> str:
    name, _, payload = text.partition(" ")
    payload = payload.strip()
    if len(payload) > 1 and payload.startswith('"') and payload.endswith('"'):
        payload = payload[1:-1]
    if not re.fullmatch(r"[a-z0-9-]+", name) or not re.fullmatch(r"[\w .,:+\\-]*", payload):
        raise ValueError(f"invalid option or parameters '{text}'")
    return text


def _remote_host(spec: FieldSpec, text: str) -> str:
    """OpenVPN remote: host, host:port or [ipv6]:port."""
    host, _, port = text.rpartition(":")
    if parse_address(text) or is_hostname(text):
        return text
    if is_port(port) and (parse_address(host.strip("[]")) or is_hostname(host)):
        return text
    raise ValueError(f"'{text}' is not a valid remote host")


_CHECKERS: dict[str, Checker] = {
    "TextField": _string,
    "StrictTextField": _string,
    "InterfaceAddressField": _interface_address,
    "AddressField": _address,
    "DescriptionField": _string,
    "UpdateOnlyTextField": _string,
    "IPsec.CharonLogLevelField": _option,
    "OptionField": _option,
    "ProtocolField": _option,
    "CountryField": _option,
    "TimezoneField": _option,
    "Auth.PrivField": _option,
    "Firewall.TosField": _option,
    "Firewall.SNatModeField": _option,
    "IPsec.IPsecProposalField": _option,
    "DynDNS.ServiceField": _option,
    "DynDNS.CheckipField": _option,
    "JsonKeyValueStoreField": _shell,
    "IntegerField": _integer,
    "IntegerListField": _integer,
    "AutoNumberField": _integer,
    "OpenVPN.VPNIdField": _integer,
    "Auth.UidField": _integer,
    "Auth.GidField": _integer,
    "Firewall.FilterSequenceField": _integer,
    "Firewall.DNatSequenceField": _integer,
    "SequenceField": _integer,
    "ShaperNumberField": _integer,
    "NumericField": _number,
    "NetworkField": _network,
    "Dnsmasq.RangeAddressField": _range_address,
    "Dnsmasq.DomainIPField": _network,
    "HostnameField": _hostname,
    "Dnsmasq.HostnameField": _dnsmasq_name,
    "PortField": _port,
    "Firewall.PortMappedField": _port,
    "IPPortField": _address_port,
    "CSVListField": _csv_item,
    "MacAddressField": _mac,
    "PluginListField": _plugin,
    "UuidField": _uuid,
    "UrlField": _url,
    "EmailField": _email,
    "Base64Field": _base64,
    "Base64TextField": _encoded_text,
    "PemField": _pem,
    "WepKeyField": _wep_key,
    "Auth.StoreB64Field": _ssh_key,
    "Auth.ApiKeyField": _api_key,
    "Auth.UsernameField": _user_name,
    "Auth.ExpiresField": _expires,
    "Interfaces.DUIDField": _duid,
    "Interfaces.Dhcp4SendOptionsField": _dhcp_option,
    "Interfaces.Dhcp6SendOptionsField": _dhcp_option,
    "Firewall.AliasNameField": _alias_name,
    "Firewall.GroupNameField": _group_name,
    "IPsec.IKEAddressField": _ike_address,
    "Interfaces.VipNetworkField": _virtual_address,
    "Radvd.VipLinkLocalField": _link_local,
    "Kea.KeaOptionDataField": _pass,  # depends on the encoding, see checks/dhcp.py
    "Kea.KeaPoolsField": _pool,
    "Kea.KeaStaticRoutesField": _route_pairs,
    "Kea.KeaClasslessStaticRouteField": _classless_route,
    "OpenVPN.RemoteHostField": _remote_host,
    "Tailscale.ExitNodeField": _exit_node,
}

# OPNsense/Firewall/FieldTypes/AliasNameField.php
_PF_KEYWORDS = """
    all altq anchor antispoof any bandwidth binat bitmask block buckets cbq code codelq debug
    dnpipe dnqueue drop ether fairq fastroute file fingerprints flags floating flush for fragment
    from global group hfsc hogs hostid in include inet inet6 interval keep keepcounters l3 label
    limit linkshare load log loginterface match matches max modulate nat no on optimization os out
    overload pass pflow port prio priority priq probability proto qlimit queue quick random rdr
    realtime reassemble return ridentifier route rtable rule scrub set skip sloppy state synproxy
    syncookies table tag tagged target tbrsize timeout to tos ttl upperlimit user
"""
