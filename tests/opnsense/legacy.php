<?php

/* Lets the PHP code of OPNsense write its files, services.py checks them. */

require_once 'config.inc';
require_once 'interfaces.inc';
require_once 'util.inc';
require_once 'plugins.inc';

foreach (plugins_scan() as $path) {
    require_once $path;
}

foreach (config_read_array('wireless', 'clone', false) as $clone) {
    interfaces_wlan_configure($clone['cloneif']);
}

$writers = [
    'dhcpd_dhcp4_configure', 'dhcpd_dhcp6_configure', 'miniupnpd_configure_do', 'igmpproxy_configure_do'
];
foreach (array_filter($writers, 'function_exists') as $function) {
    $function();
}
