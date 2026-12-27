<?php

/* Lets OPNsense write the files of hostapd and wpa_supplicant, services.py checks them. */

require_once 'config.inc';
require_once 'interfaces.inc';
require_once 'util.inc';

foreach (config_read_array('wireless', 'clone', false) as $clone) {
    interfaces_wlan_configure($clone['cloneif']);
}
