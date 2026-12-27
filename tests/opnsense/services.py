"""Renders the configd templates of OPNsense and lets the services check the result."""

import subprocess
import sys
import tomllib
from pathlib import Path
from xml.etree import ElementTree

sys.path.insert(0, "/usr/local/opnsense/service")
from modules.config import Config  # noqa: E402
from modules.template import Template  # noqa: E402

UNBOUND = """server:
  chroot: ""
  include: /var/unbound/advanced.conf
  include: /var/unbound/private_domains.conf
include: /usr/local/etc/unbound.opnsense.d/*.conf
"""


def command(*arguments: str) -> None:
    done = subprocess.run(arguments, capture_output=True, text=True, check=False)
    if done.returncode:
        print(f"{arguments[0]}: {done.stdout}{done.stderr}".rstrip())


def enabled(path: str) -> bool:
    return ElementTree.parse("/conf/config.xml").findtext(path) == "1"


template = Template("/")
template.set_config(Config("/conf/config.xml").get())
for module in template.list_modules():
    try:
        template._generate(module.replace("/", "."))
    except Exception as error:
        print(f"template {module}: {error}")

if enabled("OPNsense/bind/general/enabled"):
    Path("/usr/local/etc/namedb/dnsbl.inc").touch()  # downloaded by 'bind dnsblcron'
    command("named-checkconf", "-z", "/usr/local/etc/namedb/named.conf")
if enabled("OPNsense/unboundplus/general/enabled"):
    Path("/tmp/unbound.conf").write_text(UNBOUND)
    command("unbound-checkconf", "/tmp/unbound.conf")
if enabled("OPNsense/dnscrypt-proxy/general/enabled"):
    tomllib.loads(Path("/usr/local/etc/dnscrypt-proxy/dnscrypt-proxy.toml").read_text())
