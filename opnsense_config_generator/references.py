"""Resolves references between objects.

In YAML objects are referenced by name. OPNsense wants a UUID, a refid, a gid or the name, depending
on the field; every reference is checked and translated here, so a typo is reported instead of
silently producing a rule or service that does nothing.
"""

import re
from collections.abc import Callable, Iterable, Iterator
from functools import cached_property

from .document import Document, Item
from .errors import Issue
from .fields import separator
from .reference import FieldSpec, NodeSpec, Option, option_list, port_names
from .values import (
    contains_mask,
    is_address_range,
    is_domain,
    is_number,
    is_port,
    is_port_range,
    is_wildcard,
    parse_address,
    parse_network,
    suggest,
)

BUILTIN_ALIASES = {"bogons", "bogonsv6", "virusprot", "sshlockout"}
LOCAL_DATABASE = "Local Database"

# at most IFNAMSIZ - 1 characters
_DEVICE_NAME = re.compile(r"[A-Za-z][A-Za-z0-9_.-]{0,14}")
_SERIAL_PORT = re.compile(r"/dev/cua[A-Za-z0-9.]+")
# device names that only exist when the configuration creates them
_VIRTUAL_DEVICE = re.compile(
    r"(vlan0|qinq0|lagg|bridge|gif|gre|vxlan|lo|tap|tinc|wg|ovpn[sc]|ipsec|pppoe|pptp|l2tp|ppp)[0-9.]+"
    r"|.+_wlan[0-9]+"
)

type Handler = Callable[["Names", FieldSpec, Item, str], str]


class Names:
    """Everything that can be referenced, by the name used in the YAML file."""

    def __init__(self, document: Document) -> None:
        self.document = document

    @cached_property
    def interfaces(self) -> dict[str, Item]:
        return {item.key: item for item in self.document.items("Legacy/Interfaces", "interface")}

    @cached_property
    def assigned(self) -> dict[str, Item]:
        return {name: item for name, item in self.interfaces.items() if not item.on("virtual")}

    @cached_property
    def groups(self) -> set[str]:
        return {n for n, item in self.interfaces.items() if item["type"] == "group"}

    @cached_property
    def aliases(self) -> dict[str, str]:
        """Alias name -> type; the tables OPNsense provides count as external."""
        names = {name: "external" for name in BUILTIN_ALIASES}
        names.update({f"__{name}_network": "internal" for name in self.interfaces})
        for alias in self.document.items("Firewall/Alias", "aliases.alias"):
            names[alias["name"]] = alias["type"]
        return names

    @cached_property
    def gateways(self) -> dict[str, tuple[str, str]]:
        """Gateway name -> (interface, address family), including the automatic ones."""
        result = {}
        for name, interface in self.assigned.items():
            label = interface["descr"] or name
            device = interface["if"]
            tunnel = "TUNNELV" if device.startswith(("gif", "gre")) else "VPNV"
            for family, kind, number in (
                ("inet", interface["ipaddr"], 4),
                ("inet6", interface["ipaddrv6"], 6),
            ):
                if device.startswith(("gif", "gre", "ovpnc")):
                    result[f"{label}_{tunnel}{number}".upper()] = (name, family)
                elif kind and parse_address(kind) is None:
                    result[f"{label}_{kind}".upper()] = (name, family)
                elif interface.on("gateway_interface"):
                    result[f"{label}_GW".upper()] = (name, family)
        for gateway in self.document.items("Routing/Gateways", "gateway_item"):
            result[gateway["name"]] = (gateway["interface"], gateway["ipprotocol"])
        return result

    @cached_property
    def gateway_groups(self) -> set[str]:
        groups = self.document.items("Routing/GatewayGroups", "gateway_group")
        return {group["name"] for group in groups}

    @cached_property
    def auth_servers(self) -> dict[str, str]:
        servers = self.document.items("Legacy/AuthServer", "authserver")
        return {LOCAL_DATABASE: "local", **{item["name"]: item["type"] for item in servers}}

    @cached_property
    def devices(self) -> set[str]:
        """Devices created by the configuration itself."""
        get = self.document.items
        names = {item["vlanif"] for item in get("Interfaces/Vlan", "vlan")}
        names |= {item["laggif"] for item in get("Interfaces/Lagg", "lagg")}
        names |= {item["bridgeif"] for item in get("Interfaces/Bridge", "bridged")}
        names |= {item["gifif"] for item in get("Interfaces/Gif", "gif")}
        names |= {item["greif"] for item in get("Interfaces/Gre", "gre")}
        names |= {f"lo{item['deviceId']}" for item in get("Interfaces/Loopback", "loopback")}
        names |= {f"vxlan{item['deviceId']}" for item in get("Interfaces/VxLan", "vxlan")}
        names |= {f"tap{item['deviceId']}" for item in get("Interfaces/Tap", "tap")}
        names |= {item["cloneif"] for item in get("Interfaces/Wlan", "clone")}
        names |= {item["if"] for item in get("Legacy/Ppps", "ppp")}
        names |= {f"wg{item['instance']}" for item in get("Wireguard/Server", "servers.server")}
        names |= {f"tinc{item['id']}" for item in get("Tinc/Tinc", "networks.network")}
        names |= {f"ipsec{item['reqid']}" for item in get("IPsec/Swanctl", "VTIs.VTI")}
        for item in get("OpenVPN/OpenVPN", "Instances.Instance"):
            names.add(f"ovpn{item['role'][:1]}{item['vpnid']}")
        return names


def resolve_references(document: Document) -> list[Issue]:
    names = Names(document)
    issues: list[Issue] = []
    for model in document.models.values():
        for item in model.walk():
            for path, spec in leaves(item.spec):
                handler = HANDLERS.get(spec.type)
                if handler is None or not (value := item[path]):
                    continue
                if item is model and path not in item.values:
                    continue  # default of a section that is not used
                split = separator(spec)
                resolved = []
                for part in value.split(split) if split else [value]:
                    try:
                        resolved.append(handler(names, spec, item, part))
                    except ValueError as error:
                        issues.append(item.issue(path, str(error)))
                if resolved and (path in item.values or resolved != [value]):
                    item.values[path] = split.join(resolved)
    return issues


def leaves(spec: NodeSpec, prefix: str = "") -> Iterator[tuple[str, FieldSpec]]:
    """Fields of an item including its containers, but not those of nested lists."""
    for name, child in spec.children.items():
        if isinstance(child, FieldSpec):
            yield f"{prefix}{name}", child
        elif not child.is_list:
            yield from leaves(child, f"{prefix}{name}.")


def _pick(kind: str, name: str, known: Iterable[str]) -> str:
    known = list(known)
    if name not in known:
        raise ValueError(f"unknown {kind} '{name}'{suggest(name, known)}")
    return name


def _interface(names: Names, spec: FieldSpec, item: Item, text: str) -> str:
    known = set(names.assigned)
    if spec.flag("AllowDynamic") or spec.type == "Interfaces.VipInterfaceField":
        known |= set(names.interfaces)
    elif spec.text("AllowDynamic").upper() == "S":
        known |= {name for name, entry in names.interfaces.items() if entry["ipaddr"]}
    filters = spec.props.get("filters", {})
    assert isinstance(filters, dict)
    if "virtual" in filters:
        known &= set(names.assigned)
    if "if" in filters:
        known -= {"lo0"}
    if "type" in filters or spec.type in (
        "Interfaces.VipInterfaceField",
        "Firewall.InterfaceField",
    ):
        known -= names.groups
    if spec.type == "Interfaces.VipInterfaceField":
        known -= {"enc0"}
    if spec.type == "Firewall.InterfaceField":
        known |= {"lo0", "enc0"} & set(names.interfaces)
    if text not in known and text in ("openvpn", "wireguard", "enc0"):
        raise ValueError(f"'{text}' only exists while the corresponding VPN service is enabled")
    _pick("interface", text, sorted(known))
    if "enable" in filters and not names.interfaces[text].on("enable"):
        raise ValueError(f"interface '{text}' is disabled")
    if "ipaddr" in filters and names.interfaces[text]["ipaddr"] == "dhcp":
        raise ValueError(f"interface '{text}' has no static address")
    return text


def _bridge_member(names: Names, spec: FieldSpec, item: Item, text: str) -> str:
    _pick("interface", text, names.assigned)
    if names.assigned[text]["if"].startswith(("gre", "lo")):
        raise ValueError(f"interface '{text}' cannot be a bridge member")
    return text


def _network_or_alias(names: Names, spec: FieldSpec, item: Item, text: str) -> str:
    if text in ("any", "(self)"):
        return text
    if parse_address(text) or parse_network(text):
        return text.lower()
    if text in names.interfaces or text.removesuffix("ip") in names.assigned:
        return text
    if (kind := names.aliases.get(text)) is not None:
        if kind == "port":
            raise ValueError(f"'{text}' is a port alias, expected addresses")
        return text
    if text.lower() == "self":
        raise ValueError("write '(self)' for the addresses of this firewall")
    choices = [*names.assigned, *(f"{name}ip" for name in names.assigned)]
    choices += [name for name, kind in names.aliases.items() if kind != "port"]
    raise ValueError(f"'{text}' is no address, network, interface or alias{suggest(text, choices)}")


def _port(names: Names, spec: FieldSpec, item: Item, text: str) -> str:
    if not spec.flag("EnableAlias") or text == "any" or text in port_names():
        return text
    if is_port(text) or is_port_range(text):
        return text
    ports = [name for name, kind in names.aliases.items() if kind == "port"]
    if text in names.aliases and text not in ports:
        raise ValueError(f"alias '{text}' does not contain ports")
    return _pick("port alias", text, ports)


def _alias_content(names: Names, spec: FieldSpec, item: Item, text: str) -> str:
    """OPNsense/Firewall/FieldTypes/AliasContentField.php"""
    kind = item["type"]
    nested = text in names.aliases and text != item["name"]
    plain = text.removeprefix("!")
    match kind:
        case "port":
            text = text.replace("-", ":") if is_port_range(text) else text
            valid = is_port(text) or is_port_range(text, ":") or names.aliases.get(text) == "port"
        case "host":
            valid = bool(parse_address(plain)) or is_address_range(text)
            valid = valid or nested or is_domain(text)
        case "network":
            valid = bool(parse_address(plain) or parse_network(plain) or is_wildcard(plain))
            valid = valid or is_address_range(text) or nested
        case "networkgroup":
            return _pick("alias", text, names.aliases)
        case "geoip":
            return _pick("country code", text, (*option_list("countries"), "XK"))
        case "mac":
            valid = re.fullmatch(r"[0-9A-Fa-f]{2}(:[0-9A-Fa-f]{2}){1,5}", text) is not None
        case "dynipv6host":
            valid = text.startswith("::") and parse_address(text) is not None
        case "asn":
            valid = is_number(text, 1, 4294967296)
        case "authgroup":
            return _group_id(names, spec, item, text)
        case _:
            valid = True
    if not valid:
        raise ValueError(f"'{text}' is not valid in an alias of type '{kind}'")
    return text


def _gateway(names: Names, spec: FieldSpec, item: Item, text: str) -> str:
    known = set(names.gateways)
    action = spec.text("ConfigdPopulateAct")
    if action.endswith("-g"):
        known |= names.gateway_groups
    if action == "interface gateways list":
        known |= {"Null4", "Null6"}
    if parse_address(text):
        raise ValueError(f"'{text}': use the name of an entry in 'gateways', not its address")
    return _pick("gateway", text, sorted(known))


def _option_list(names: Names, spec: FieldSpec, item: Item, text: str) -> str:
    if "gateways list" in spec.text("ConfigdPopulateAct"):
        return _gateway(names, spec, item, text)
    return text


def _schedule(names: Names, spec: FieldSpec, item: Item, text: str) -> str:
    schedules = names.document.items("Legacy/Schedules", "schedule")
    return _pick("schedule", text, [entry["name"] for entry in schedules])


def _category(names: Names, spec: FieldSpec, item: Item, text: str) -> str:
    entries = names.document.items("Firewall/Category", "categories.category")
    return _pick("category", text, [entry["name"] for entry in entries])


def _certificate(names: Names, spec: FieldSpec, item: Item, text: str) -> str:
    kind = spec.text("type") or "cert"
    label, model, path = {
        "ca": ("certificate authority", "Trust/Ca", "ca"),
        "crl": ("revocation list", "Legacy/Crl", "crl"),
        "cert": ("certificate", "Trust/Cert", "cert"),
    }[kind]
    entries = names.document.items(model, path)
    matches = {entry["refid"] for entry in entries if text in (entry["refid"], entry["descr"])}
    if len(matches) > 1:
        raise ValueError(f"several entries are called '{text}', use 'refid'")
    if not matches:
        _pick(label, text, [entry["descr"] for entry in entries])
    return matches.pop()


def _group_id(names: Names, spec: FieldSpec, item: Item, text: str) -> str:
    groups = {g["name"]: g["gid"] for g in names.document.items("Auth/Group", "group")}
    return text if text in groups.values() else groups[_pick("group", text, groups)]


def _group_name(names: Names, spec: FieldSpec, item: Item, text: str) -> str:
    return _pick("group", text, [g["name"] for g in names.document.items("Auth/Group", "group")])


def _user_id(names: Names, spec: FieldSpec, item: Item, text: str) -> str:
    users = {user["name"]: user["uid"] for user in names.document.items("Auth/User", "user")}
    return text if text in users.values() else users[_pick("user", text, users)]


def _auth_server(names: Names, spec: FieldSpec, item: Item, text: str) -> str:
    filters = spec.props.get("filters", {})
    assert isinstance(filters, dict)
    wanted = str(filters.get("type", "/^.*$/"))
    known = [name for name, kind in names.auth_servers.items() if contains_mask(wanted, kind)]
    return _pick("authentication server", text, known)


def _virtual_ip(names: Names, spec: FieldSpec, item: Item, text: str) -> str:
    wanted = spec.text("type").split(",")
    entries = [e for e in names.document.items("Interfaces/Vip", "vip") if e["mode"] in wanted]
    for entry in entries:
        if text in (entry.key, entry["subnet"], entry["descr"]):
            return entry.key
    raise ValueError(
        f"no virtual IP of type {' or '.join(wanted)} with address or description '{text}'"
        + suggest(text, [entry["subnet"] for entry in entries])
    )


def _by_uuid(kind: str, entries: list[Item], field: str, text: str) -> str:
    matches = [entry.key for entry in entries if text in (entry.key, entry[field])]
    if len(matches) > 1:
        raise ValueError(f"several entries are called '{text}', use the UUID")
    if not matches:
        _pick(kind, text, [entry[field] for entry in entries])
    return matches[0]


def _ipsec_pool(names: Names, spec: FieldSpec, item: Item, text: str) -> str:
    if text == "radius":
        return text
    return _by_uuid("pool", names.document.items("IPsec/Swanctl", "Pools.Pool"), "name", text)


def _openvpn_server(names: Names, spec: FieldSpec, item: Item, text: str) -> str:
    instances = names.document.items("OpenVPN/OpenVPN", "Instances.Instance")
    servers = [instance for instance in instances if instance["role"] == "server"]
    return _by_uuid("OpenVPN server", servers, "description", text)


def _device(names: Names, spec: FieldSpec, item: Item, text: str) -> str:
    if spec.name == "ports" and item["type"] == "ppp":  # interfaces.inc opens the modem as a file
        if not _SERIAL_PORT.fullmatch(text):
            raise ValueError(f"'{text}' is no serial port, expected something like /dev/cuaU0")
        return text
    if not _DEVICE_NAME.fullmatch(text):
        raise ValueError(f"'{text}' is no device name, expected something like vtnet0")
    if _VIRTUAL_DEVICE.fullmatch(text) and text not in names.devices and text != "lo0":
        raise ValueError(f"device '{text}' is not defined{suggest(text, sorted(names.devices))}")
    return text


def _interface_device(names: Names, spec: FieldSpec, item: Item, text: str) -> str:
    return _device(names, spec, item, text) if spec.name == "if" else text


def _link_interface(names: Names, spec: FieldSpec, item: Item, text: str) -> str:
    """LinkAddressField.php: an interface or its CARP address, written as 'wan_vip1'."""
    vips = names.document.items("Interfaces/Vip", "vip")
    known = [f"{vip['interface']}_vip{vip['vhid']}" for vip in vips if vip["mode"] == "carp"]
    return _pick("interface", text, [*names.assigned, *known])


def _related(names: Names, spec: FieldSpec, item: Item, text: str) -> str:
    """ModelRelationField: the target is found by the text OPNsense displays for it."""
    models = spec.props["Model"]
    assert isinstance(models, dict)
    choices: list[str] = []
    exact: dict[str, Item] = {}
    found: dict[str, Item] = {}
    rejected = ""
    for relation in models.values():
        assert isinstance(relation, dict)
        model = _model_name(names, str(relation["source"]))
        for target in names.document.items(model, str(relation["items"])):
            label, short = _labels(relation, target)
            choices.append(short or label)
            if text not in (target.key, label, short):
                continue
            if reason := _filtered(relation, target):
                rejected = reason
            elif text in (target.key, label):
                exact[target.key] = target
            else:
                found[target.key] = target
    found = exact or found
    if len(found) == 1 or (found and spec.type == "Quagga.GroupedModelRelationField"):
        return next(iter(found))  # the lines of a prefix list or route map share their name
    if found:
        raise ValueError(f"several entries are called '{text}', use the UUID")
    if rejected:
        raise ValueError(f"'{text}' cannot be used here: {rejected}")
    raise ValueError(f"unknown {spec.name} '{text}'{suggest(text, choices)}")


def _model_name(names: Names, source: str) -> str:
    """'OPNsense.monit.monit' -> 'Monit/Monit'."""
    wanted = source.removeprefix("OPNsense.").replace(".", "/").lower()
    return next(name for name in names.document.models if name.lower() == wanted)


def _labels(relation: dict[str, Option], target: Item) -> tuple[str, str]:
    """What OPNsense displays for the target and, if that is several fields, its main one."""
    display = str(relation["display"]).split(",")
    template = str(relation.get("display_format", "")) or " ".join(["%s"] * len(display))
    label = " ".join((template % tuple(_displayed(target, field) for field in display)).split())
    own = [_displayed(target, field) for field in display if field in _OWN_NAMES]
    return label, own[0] if len(display) > 1 and own else ""


def _displayed(target: Item, field: str) -> str:
    spec = target.spec.children.get(field)
    if not isinstance(spec, FieldSpec):
        return ""  # a BGP peer group has no description, although its relation displays one
    return spec.options.get(target[field], "") or target[field]


_OWN_NAMES = (  # identify an entry without the other fields displayed next to them
    *("accesslistName", "basicauthuser", "FromDomain", "HeaderType"),  # Caddy
    *("name", "subnet", "description"),
)


def _filtered(relation: dict[str, Option], target: Item) -> str:
    filters = relation.get("filters", {})
    assert isinstance(filters, dict)
    for field, mask in filters.items():
        if target[field] and not contains_mask(str(mask), target[field]):
            if field == "enabled":
                return "it is disabled"
            return f"its {field} is '{target[field]}'"
    return ""


HANDLERS: dict[str, Handler] = {
    "InterfaceField": _interface,
    "Interfaces.VipInterfaceField": _interface,
    "Firewall.InterfaceField": _interface,
    "Unbound.UnboundInterfaceField": _interface,
    "Interfaces.BridgeMemberField": _bridge_member,
    "NetworkAliasField": _network_or_alias,
    "Firewall.NetworkMappedField": _network_or_alias,
    "PortField": _port,
    "Firewall.PortMappedField": _port,
    "Firewall.AliasContentField": _alias_content,
    "GatewayField": _gateway,
    "Routing.GatewayGroupItemField": _gateway,
    "JsonKeyValueStoreField": _option_list,
    "Firewall.ScheduleField": _schedule,
    "Firewall.CategoryField": _category,
    "CertificateField": _certificate,
    "AuthGroupField": _group_id,
    "GroupNameField": _group_name,
    "Auth.MemberField": _user_id,
    "AuthenticationServerField": _auth_server,
    "VirtualIPField": _virtual_ip,
    "IPsec.PoolsField": _ipsec_pool,
    "OpenVPN.OpenVPNServerField": _openvpn_server,
    "DeviceField": _device,
    "StrictTextField": _interface_device,
    "LinkInterfaceField": _link_interface,
    "Interfaces.VlanInterfaceField": _device,
    "Interfaces.LaggInterfaceField": _device,
    "ModelRelationField": _related,
    "Quagga.GroupedModelRelationField": _related,
}
