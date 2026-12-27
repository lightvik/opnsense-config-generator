"""Conversion of single values, independent of the section they are used in."""

import pytest

from opnsense_config_generator.fields import parse
from opnsense_config_generator.reference import FieldSpec, load_model
from opnsense_config_generator.values import is_domain, is_hostname, matches_mask


def _spec(kind: str, **props) -> FieldSpec:
    return FieldSpec("field", kind, "Test", props)


@pytest.mark.parametrize(
    ("spec", "raw", "expected"),
    [
        (_spec("BooleanField"), True, "1"),
        (_spec("BooleanField"), "no", "0"),
        (_spec("TextField"), 5, "5"),
        (_spec("IntegerField"), "007", "7"),
        (_spec("OptionField", OptionValues={"TCP": "", "UDP": ""}), "tcp", "TCP"),
        (_spec("OptionField", OptionValues={"0": "off", "1": "on"}), True, "1"),
        (_spec("CSVListField"), ["a", "b"], "a,b"),
        (_spec("CSVListField"), "a, b", "a,b"),
        (_spec("NetworkField"), "192.0.2.0/24", "192.0.2.0/24"),
        (_spec("NetworkField", AsList="Y"), ["192.0.2.1", "2001:db8::1"], "192.0.2.1,2001:db8::1"),
        (_spec("PortField"), "443", "443"),
        (_spec("PortField", EnableWellKnown="Y"), "https", "https"),
        (_spec("PortField", EnableRanges="Y"), "8000-8080", "8000-8080"),
        (_spec("MacAddressField"), "00:00:5e:00:53:01", "00:00:5e:00:53:01"),
        (_spec("HostnameField", IpAllowed="Y"), "192.0.2.1", "192.0.2.1"),
        (_spec("JsonField"), {"a": 1}, "eyJhIjoxfQ=="),
    ],
)
def test_accepted(spec: FieldSpec, raw: object, expected: str) -> None:
    assert parse(spec, raw) == expected


@pytest.mark.parametrize(
    ("spec", "raw", "message"),
    [
        (_spec("BooleanField"), "maybe", "expected true or false"),
        (_spec("TextField"), True, 'quote it if you mean the word: "true"'),
        (_spec("TextField"), ["a"], "expected a single value, not a list"),
        (_spec("TextField"), {"a": "b"}, "expected a single value"),
        (_spec("TextField", Required="Y"), "", "must not be empty"),
        (_spec("DescriptionField"), "a\nb", "must be a single line"),
        (_spec("StrictTextField"), "a b", "must not contain spaces"),
        (_spec("IntegerField"), "1.5", "'1.5' is not an integer"),
        (_spec("IntegerField", MinimumValue="1", MaximumValue="9"), "10", "out of range (1..9)"),
        (_spec("OptionField", OptionValues={"pass": "", "block": ""}), "deny", "one of: pass, bl"),
        (_spec("OptionField", OptionValues={"pass": "", "block": ""}), "blok", "did you mean 'bl"),
        (_spec("NetworkField"), "192.0.2.300", "'192.0.2.300'"),
        (_spec("NetworkField", NetMaskRequired="Y"), "192.0.2.1", "'192.0.2.1'"),
        (_spec("NetworkField", AddressFamily="ipv4"), "2001:db8::1", "'2001:db8::1'"),
        (_spec("PortField"), "70000", "'70000'"),
        (_spec("PortField"), "8000-8080", "'8000-8080'"),
        (_spec("MacAddressField"), "00:00:5e", "'00:00:5e'"),
        (_spec("HostnameField"), "a_b.example.com", "'a_b.example.com'"),
        (_spec("TextField", Mask="/^[a-z]+$/", ValidationMessage="Letters."), "A1", "(Letters.)"),
        (_spec("Base64Field"), "%", "Base64"),
        (_spec("PemField"), "-----BEGIN", "PEM"),
        (_spec("EmailField"), "nobody", "'nobody'"),
        (_spec("UrlField"), "example.com", "'example.com'"),
        (_spec("Auth.ExpiresField"), "2030-01-01", "expected MM/DD/YYYY"),
        (_spec("Auth.StoreB64Field"), "ssh-rsa AAAA", "public key"),
        (_spec("Interfaces.VipNetworkField"), "gateway", "'gateway' is no IP address"),
        (_spec("Radvd.VipLinkLocalField"), "2001:db8::1", "link-local"),
    ],
)
def test_rejected(spec: FieldSpec, raw: object, message: str) -> None:
    with pytest.raises(ValueError) as caught:
        parse(spec, raw)
    assert message in str(caught.value)


def test_secrets_do_not_appear_in_messages() -> None:
    spec = FieldSpec("password", "TextField", "Test", {"Mask": "/^[a-z]+$/"})
    with pytest.raises(ValueError) as caught:
        parse(spec, "HUNTER2")
    assert "HUNTER2" not in str(caught.value)


def test_ssh_keys_are_stored_the_way_auth_inc_reads_them() -> None:
    key = "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIAABAgMEBQYHCAkKCwwNDg8QERITFBUWFxgZGhscHR4f a@b"
    spec = load_model("Auth/User").root.children["user"].children["authorizedkeys"]  # type: ignore[union-attr]
    assert isinstance(spec, FieldSpec)
    import base64

    assert base64.b64decode(parse(spec, [key, key])).decode() == f"{key}\n{key}"


@pytest.mark.parametrize(
    ("name", "host", "domain"),
    [
        ("example.com", True, True),
        ("a_b", False, True),
        ("-a", False, False),
        ("a..b", False, False),
    ],
)
def test_names(name: str, host: bool, domain: bool) -> None:
    assert (is_hostname(name), is_domain(name)) == (host, domain)


def test_masks_match_the_whole_value() -> None:
    assert matches_mask("/^[a-z]{1,3}$/i", "ABC")
    assert not matches_mask("/[a-z]{1,3}/", "abcd")
    assert not matches_mask("/^[^\\t]$/u", "\t")


@pytest.mark.parametrize("character", ["\0", "\x01", "\x0b", "\x1f", "\ud800", "\ufffe"])
def test_characters_that_xml_cannot_store(character: str) -> None:
    with pytest.raises(ValueError, match=r"must not contain the control character U\+[0-9A-F]{4}"):
        parse(_spec("TextField"), f"a{character}")
