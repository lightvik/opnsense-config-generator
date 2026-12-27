"""Prints the YAML format: every key with its default and the kind of value it takes."""

from collections.abc import Iterator

from .fields import limits, options, separator
from .layout import PLUGINS
from .reference import FieldSpec
from .schema import AUTOMATIC, Branch, Leaf, Listing, Node, yaml_tree

_KINDS = {
    "BooleanField": "bool",
    "PresenceField": "bool",
    "IntegerField": "int",
    "IntegerListField": "int",
    "AutoNumberField": "int",
    "OpenVPN.VPNIdField": "int",
    "Auth.UidField": "int",
    "Auth.GidField": "int",
    "Firewall.FilterSequenceField": "int",
    "Firewall.DNatSequenceField": "int",
    "SequenceField": "int",
    "ShaperNumberField": "int",
    "NumericField": "number",
    "HostnameField": "host name",
    "Dnsmasq.HostnameField": "host name",
    "Dnsmasq.RangeAddressField": "address",
    "Dnsmasq.DomainIPField": "address",
    "IPPortField": "address:port",
    "MacAddressField": "MAC address",
    "UrlField": "URL",
    "EmailField": "email address",
    "Base64Field": "Base64",
    "PemField": "PEM",
    "WepKeyField": "WEP key",
    "UuidField": "UUID",
    "PasswordField": "password or its hash",
    "Sha256PasswordField": "password or its SHA-256 hash",
    "PluginListField": "package name",
    "JsonField": "any mapping",
    "Auth.StoreB64Field": "OpenSSH public key",
    "Auth.ApiKeyField": "key|SHA-512 crypt hash",
    "Auth.ExpiresField": "MM/DD/YYYY",
    "Auth.MemberField": "user",
    "AuthGroupField": "group",
    "GroupNameField": "group",
    "AuthenticationServerField": "authentication server",
    "TimezoneField": "time zone",
    "CountryField": "country code",
    "InterfaceField": "interface",
    "Interfaces.VipInterfaceField": "interface",
    "Interfaces.BridgeMemberField": "interface",
    "Firewall.InterfaceField": "interface",
    "Unbound.UnboundInterfaceField": "interface",
    "DeviceField": "device",
    "LinkInterfaceField": "interface or <interface>_vip<vhid>",
    "Interfaces.VlanInterfaceField": "device",
    "Interfaces.LaggInterfaceField": "device",
    "GatewayField": "gateway",
    "Routing.GatewayGroupItemField": "gateway",
    "VirtualIPField": "address of a virtual IP",
    "CertificateField": "certificate",
    "NetworkAliasField": "network, interface or alias",
    "Firewall.NetworkMappedField": "network, interface or alias",
    "Firewall.AliasContentField": "depends on type",
    "Firewall.ScheduleField": "schedule",
    "Firewall.CategoryField": "category",
    "Interfaces.Dhcp4SendOptionsField": "option",
    "Interfaces.Dhcp6SendOptionsField": "option",
    "Interfaces.Dhcp4RequestOptionsField": "option",
    "Interfaces.Dhcp6RequestOptionsField": "option",
    "IPsec.IKEAddressField": "address, network or host name",
    "IPsec.PoolsField": "pool",
    "OpenVPN.OpenVPNServerField": "OpenVPN server",
    "OpenVPN.RemoteHostField": "host:port",
    "Kea.KeaPoolsField": "range or network",
    "Kea.KeaOptionDataField": "depends on the encoding",
    "Radvd.VipLinkLocalField": "address of a virtual IP",
    "Tailscale.ExitNodeField": "address of the exit node",
}
_FILES = {
    "Auth.PrivField": "privileges",
    "TimezoneField": "timezones",
    "CountryField": "countries",
    "ProtocolField": "protocols",
}


def describe(section: str | None = None) -> str:
    """Markdown with one YAML skeleton per top level section."""
    chapters = []
    for name, node in yaml_tree().children.items():
        if section in (None, name):
            title = f"## {name}\n\n"
            if name in PLUGINS:
                title += f"Plugin: {', '.join(PLUGINS[name])}\n\n"
            body = "\n".join(line.rstrip() for line in _lines(name, node, ""))
            chapters.append(f"{title}```yaml\n{body}\n```\n")
    return "\n".join(chapters)


def _lines(key: str, node: Node, indent: str) -> Iterator[str]:
    if isinstance(node, Leaf):
        yield f"{indent}{key}: {_default(node)}".ljust(44) + f" # {_kind(node)}"
    elif isinstance(node, Listing) and node.spec.is_keyed:
        yield f"{indent}{key}:"
        yield f"{indent}  wan:".ljust(44) + " # wan, lan, opt1, opt2, ..."
        yield from _children(node.item, f"{indent}    ")
    elif isinstance(node, Listing):
        yield f"{indent}{key}:"
        for number, line in enumerate(_children(node.item, f"{indent}    ")):
            yield line if number else f"{indent}  - {line.lstrip()}"
    else:
        yield f"{indent}{key}:"
        yield from _children(node, f"{indent}  ")


def _children(branch: Branch, indent: str) -> Iterator[str]:
    ordered = sorted(branch.children.items(), key=lambda item: not isinstance(item[1], Leaf))
    for key, child in ordered:
        yield from _lines(key, child, indent)


def _default(leaf: Leaf) -> str:
    spec, value = leaf.spec, leaf.spec.default
    if spec.type in ("BooleanField", "PresenceField"):
        return "true" if (value == "1") != leaf.invert else "false"
    split = separator(spec)
    if split and value:
        return "[" + ", ".join(_quoted(part) for part in value.split(split)) + "]"
    return _quoted(value) if value else ""


def _quoted(text: str) -> str:
    special = text != text.strip() or any(char in text for char in ":#[]{},&*!|>'\"%@`")
    return f'"{text}"' if special else text


def _kind(leaf: Leaf) -> str:
    spec = leaf.spec
    kind = _choices(spec) or _KINDS.get(spec.type) or _special(spec)
    low, high = limits(spec)
    if low or high:
        kind += f" {low}..{high}"
    if separator(spec):
        kind = f"list: {kind}"
    if leaf.required:
        kind += "; required"
    elif spec.type in AUTOMATIC:
        kind += "; automatic"
    return kind


def _choices(spec: FieldSpec) -> str:
    if spec.type == "InterfaceAddressField":
        address = "address/prefix" if spec.flag("NetMaskAllowed", True) else "address"
        return " | ".join((address, *spec.options))
    if "list dhcp_options" in spec.text("ConfigdPopulateAct"):
        return "DHCP option number"
    if spec.text("ConfigdPopulateAct") == "interface wlan regdomain country":
        return "wireless_countries in opnsense_reference/options.json"
    if spec.type in _FILES:
        return f"{_FILES[spec.type]} in opnsense_reference/options.json"
    return " | ".join(choice or '""' for choice in options(spec))


def _special(spec: FieldSpec) -> str:
    if spec.type == "Interfaces.VipNetworkField":
        return "int 0..128" if spec.name == "subnet_bits" else "address"
    if spec.type in ("NetworkField", "AddressField"):
        kind = {"ipv4": "IPv4 ", "ipv6": "IPv6 "}.get(spec.text("AddressFamily").lower(), "")
        if spec.flag("NetMaskRequired"):
            return f"{kind}network"
        plain = spec.type == "AddressField" or not spec.flag("NetMaskAllowed", True)
        return kind + ("address" if plain else "address or network")
    if spec.type in ("PortField", "Firewall.PortMappedField"):
        kind = "port, range" if spec.flag("EnableRanges") else "port"
        return f"{kind} or alias" if spec.flag("EnableAlias") else kind
    if spec.type in ("ModelRelationField", "Quagga.GroupedModelRelationField"):
        relations = spec.props["Model"]
        assert isinstance(relations, dict)
        targets = [
            str(r["items"]).split(".")[-1] for r in relations.values() if isinstance(r, dict)
        ]
        article = "an" if targets[0][0].lower() in "aeiou" else "a"
        return f"name of {article} {' or '.join(targets)}"
    if "gateways list" in spec.text("ConfigdPopulateAct"):
        return "gateway"
    return "text"
