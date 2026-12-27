"""What ifconfig prints on FreeBSD, for the static addresses in config.xml."""

import ipaddress
from xml.etree import ElementTree

interfaces = ElementTree.parse("/conf/config.xml").find("interfaces")
for interface in interfaces if interfaces is not None else ():
    if interface.findtext("virtual") == "1":
        continue
    print(f"{interface.findtext('if')}: flags=8843<UP,BROADCAST,RUNNING,MULTICAST> mtu 1500")
    print("\tether 02:00:00:00:00:01")
    for address, prefix in (("ipaddr", "subnet"), ("ipaddrv6", "subnetv6")):
        try:
            text = f"{interface.findtext(address)}/{interface.findtext(prefix)}"
            value = ipaddress.ip_interface(text)
        except ValueError:
            continue
        if value.version == 4:
            mask = f"{int(value.netmask):#010x}"
            print(f"\tinet {value.ip} netmask {mask} broadcast {value.network.broadcast_address}")
        else:
            print(f"\tinet6 {value.ip} prefixlen {value.network.prefixlen}")
