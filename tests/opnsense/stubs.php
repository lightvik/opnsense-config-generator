<?php

/* Loaded before every script, see check.sh. Replaces what only exists on a running firewall. */

namespace Phalcon\Filter {
    class Validation
    {
        public function add($field, $validator)
        {
            return $this;
        }

        public function validate($data)
        {
            return [];
        }
    }
}

namespace OPNsense\Core {
    class Backend
    {
        public function getLastRestart()
        {
            return time();
        }

        public function configdpRun($event, $params = [], $detach = false, $timeout = 120)
        {
            return $this->configdRun(trim($event . ' ' . implode(' ', $params)));
        }

        public function configdRun($event, $detach = false, $timeout = 120, $poll_timeout = 2)
        {
            $cnf = simplexml_load_file('/conf/config.xml');
            $names = fn($path) => array_map('strval', $cnf->xpath($path) ?: []);
            $gateways = array_merge($names('/opnsense/OPNsense/Gateways/gateway_item/name'), ['Null4', 'Null6']);
            switch ($event) {
                case 'interface gateways list -g':
                    $list = array_merge($gateways, $names('/opnsense/gateways/gateway_group/name'));
                    break;
                case 'interface gateways list':
                case 'interface gateways list -l':
                    $list = $gateways;
                    break;
                case 'system list shells':
                    $list = ['/bin/sh', '/bin/csh', '/bin/tcsh'];
                    break;
                case 'system list timezones':
                    $list = \DateTimeZone::listIdentifiers();
                    break;
                case 'system list locales':
                    $source = file_get_contents('/usr/local/etc/inc/system.inc');
                    preg_match_all("/\\\$locales\['([^']+)'\]/", $source, $matches);
                    $list = $matches[1];
                    break;
                case 'system ha options':
                    $list = [];
                    foreach (glob('/usr/local/etc/inc/plugins.inc.d/*.inc') as $file) {
                        if (preg_match('/_xmlrpc_sync\(\)\n\{(.*?)\n\}/s', file_get_contents($file), $body)) {
                            preg_match_all("/'id'\]?\s*=>?\s*'([^']+)'/", $body[1], $matches);
                            $list = array_merge($list, $matches[1]);
                        }
                    }
                    break;
                case 'ddclient opnbackend supported':
                case 'stunnel ssl ciphers':
                case 'tinc list ciphers':
                    /* these scripts work everywhere */
                    return shell_exec($this->actions()[$event]['command'] . ' 2>/dev/null');
                case 'configd actions json':
                    return json_encode($this->actions());
                case 'interface list ifconfig':
                    $devices = [];
                    foreach (range(0, 9) as $number) {
                        $devices["vtnet{$number}"] = [
                            'is_physical' => true,
                            'macaddr' => '',
                            'flags' => ['up', 'broadcast'],
                        ];
                    }
                    foreach ($names('/opnsense/laggs/lagg/laggif') as $name) {
                        $devices[$name] = $devices['vtnet0'];
                    }
                    return json_encode($devices);
                case 'interface wlan regdomain country':
                case 'interface wlan regdomain domain':
                    $script = '/usr/local/opnsense/scripts/interfaces/list_regdomain.py';
                    return shell_exec("python3 $script " . basename(strtr($event, ' ', '/')));
                case 'interface list wlan-adapters':
                    $list = ['ath0'];
                    break;
                default:
                    /* option numbers of the DHCP servers and similar open lists */
                    $list = str_contains($event, 'dhcp_options') ? range(0, 255) : [];
            }
            return json_encode(array_combine($list, $list));
        }

        private function actions()
        {
            $result = [];
            foreach (glob('/usr/local/opnsense/service/conf/actions.d/actions_*.conf') as $file) {
                $module = substr(basename($file, '.conf'), 8);
                $section = null;
                foreach (file($file, FILE_IGNORE_NEW_LINES) as $line) {
                    if (preg_match('/^\[(.+)\]$/', $line, $match)) {
                        $section = $module . ' ' . str_replace('.', ' ', $match[1]);
                        $result[$section] = [];
                    } elseif ($section !== null && preg_match('/^(\w+):(.*)$/', $line, $match)) {
                        $result[$section][$match[1]] = trim($match[2]);
                    }
                }
            }
            return $result;
        }
    }
}
