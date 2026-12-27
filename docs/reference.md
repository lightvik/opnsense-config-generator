# Справочник формата YAML

Все ключи `config.yaml` с их значениями по умолчанию и типами. Файл создаётся командой
`opnsense-config-generator schema` из моделей OPNsense 26.7.11, вручную его не правят. Один раздел
можно вывести так: `opnsense-config-generator schema virtualip`.

Как читать таблицу типов:

- `required`: ключ обязателен. Если обязателен ключ внутри раздела, сам раздел можно не указывать.
- `automatic`: если не задать, генератор подберёт свободное значение сам.
- `a | b | c`: допустимые значения. `""` означает пустое значение, то есть «не выбрано».
- `list`: список `[a, b]`, для одного значения скобки не нужны.
- `interface`: `wan`, `lan`, `opt1` и так далее либо группа интерфейсов, но не описание и не имя
  устройства. `device`: имя устройства, например `vtnet0` или `vlan0.10`.
- `name of a ...`, `certificate`, `gateway`: ссылка на другую запись файла по её имени или описанию.
- `address or network`: IPv4 или IPv6, сеть с префиксом (`192.0.2.0/24`).
- Списки, вынесенные в `opnsense_reference/options.json` (часовые пояса, права, протоколы), слишком
  длинные для этого файла.

Ограничения, которые зависят от нескольких ключей, здесь не показаны. О них сообщает команда
`render`, а раздел [README](../README.md#формат-yaml) объясняет общие правила.

## system

```yaml
system:
  theme: opnsense                            # text
  bypassstaticroutes: false                  # bool
  hostname:                                  # host name; required
  domain:                                    # host name; required
  timezone: Etc/UTC                          # timezones in opnsense_reference/options.json
  language: en_US                            # en_US | zh_CN | zh_TW | cs_CZ | fr_FR | de_DE | el_GR | it_IT | ja_JP | ko_KR | no_NO | fa_IR | pl_PL | pt_BR | pt_PT | ru_RU | es_ES | tr_TR | uk_UA | vi_VN
  dnssearchdomain:                           # list: text
  dnsallowoverride: true                     # bool
  dnsallowoverride_exclude:                  # list: interface
  dnslocalhost: false                        # bool
  prefer_ipv4: false                         # bool
  gw_switch_default: false                   # bool
  disableconsolemenu: true                   # bool
  usevirtualterminal: true                   # bool
  serialspeed:                               # 1500000 | 115200 | 57600 | 38400 | 19200 | 14400 | 9600
  serialusb: false                           # bool
  primaryconsole:                            # video | serial | efi | null
  secondaryconsole:                          # video | serial | efi | null
  autologout:                                # int 1..
  deployment:                                # development
  sudo_allow_wheel:                          # 1 | 2
  sudo_allow_group:                          # group
  user_allow_gen_token:                      # list: group
  disablefilter: false                       # bool
  optimization: normal                       # normal | high-latency | aggressive | conservative
  state_policy: false                        # bool
  maximumstates:                             # int 1..
  maximumfrags:                              # int 1..
  maximumtableentries:                       # int 1..
  adaptivestart:                             # int 0..
  adaptiveend:                               # int 0..
  aliasesresolveinterval:                    # int 1..
  checkaliasesurlcert: false                 # bool
  disablereplyto: false                      # bool
  schedule_states: false                     # bool
  skip_rules_gw_down: false                  # bool
  lb_use_sticky: true                        # bool
  srctrack:                                  # int 1..
  pf_share_forward: true                     # bool
  pf_disable_force_gw: false                 # bool
  keepcounters: false                        # bool
  pfdebug:                                   # none | urgent | misc | loud
  syncookies:                                # always | adaptive
  syncookies_adaptstart:                     # int 0..99
  syncookies_adaptend:                       # int 0..99
  disablenatreflection: true                 # bool
  enablebinatreflection: false               # bool
  enablenatreflectionhelper: false           # bool
  no_ipv6_rfc4890_req: false                 # bool
  no_port0_block: false                      # bool
  no_sshlockout: false                       # bool
  no_virusprot: false                        # bool
  powerd_enable: false                       # bool
  powerd_ac_mode: hadp                       # hadp | adp | min | max
  powerd_battery_mode: hadp                  # hadp | adp | min | max
  powerd_normal_mode: hadp                   # hadp | adp | min | max
  crypto_hardware:                           # list: hifn | padlock | qat | safe
  thermal_hardware:                          # amdtemp | coretemp
  use_mfs_var: false                         # bool
  max_mfs_var:                               # int 1..99
  use_mfs_tmp: false                         # bool
  max_mfs_tmp:                               # int 1..99
  use_swap_file:                             # 2048
  disablebeep: false                         # bool
  dns_servers:
    - address:                               # address; required
      gateway:                               # gateway
  webgui:
    protocol: https                          # http | https
    port:                                    # port
    ssl_certref:                             # certificate
    ssl_ciphers:                             # list: text
    ssl_hsts: false                          # bool
    interfaces:                              # list: interface
    althostnames:                            # list: host name
    compression:                             # 1 | 5 | 9
    session_timeout:                         # int 1..
    authmode:                                # list: authentication server
    disablehttpredirect: false               # bool
    httpaccesslog: false                     # bool
    quietlogin: false                        # bool
    nodnsrebindcheck: false                  # bool
    nohttpreferercheck: false                # bool
    noroot: false                            # bool
    noantilockout: false                     # bool
    password_policy_duration:                # int 1..
    enable_password_policy_constraints: false # bool
    password_policy_length:                  # int 8..16
    password_policy_complexity: false        # bool
    password_policy_compliance: false        # bool
  ssh:
    enabled: false                           # bool
    port:                                    # port
    interfaces:                              # list: interface
    permitrootlogin: false                   # bool
    passwordauth: false                      # bool
    kex:                                     # list: text
    ciphers:                                 # list: text
    macs:                                    # list: text
    keys:                                    # list: text
    keysig:                                  # list: text
    rekeylimit:                              # default 60s | default 600s | 512M 60s | 512M 600s | 512M 1h | 1G 60s | 1G 1h
  bogons:
    interval: monthly                        # monthly | weekly | daily
  firmware:
    mirror:                                  # text
    flavour:                                 # text
    plugins:                                 # list: package name
    type:                                    # text
    subscription:                            # text
    reboot: false                            # bool
    aux: false                               # bool
  groups:
    - gid:                                   # int; automatic
      name:                                  # text; required
      description:                           # text
      priv:                                  # list: privileges in opnsense_reference/options.json
      members:                               # list: user
      source_networks:                       # list: address or network
      uuid:                                  # UUID
  users:
    - uid:                                   # int; automatic
      name:                                  # text; required
      enabled: true                          # bool
      expires:                               # MM/DD/YYYY
      authorized_keys:                       # list: OpenSSH public key
      otp_seed:                              # text
      shell:                                 # text
      password:                              # password or its hash
      landing_page:                          # text
      comment:                               # text
      email:                                 # text
      apikeys:                               # list: key|SHA-512 crypt hash
      priv:                                  # list: privileges in opnsense_reference/options.json
      language:                              # en_US | zh_CN | zh_TW | cs_CZ | fr_FR | de_DE | el_GR | it_IT | ja_JP | ko_KR | no_NO | fa_IR | pl_PL | pt_BR | pt_PT | ru_RU | es_ES | tr_TR | uk_UA | vi_VN
      description:                           # text
      uuid:                                  # UUID
  authservers:
    - name:                                  # text; required
      type:                                  # ldap | ldap-totp | radius | totp; required
      refid:                                 # text
      host:                                  # host name
      radius_auth_port:                      # port
      radius_acct_port:                      # port
      radius_secret:                         # text
      radius_timeout:                        # int 1..
      radius_stationid:                      # text
      radius_protocol:                       # PAP | MSCHAPv2
      radius_nasipaddress:                   # address
      sync_memberof: false                   # bool
      sync_memberof_groups:                  # list: group
      sync_default_groups:                   # list: group
      sync_create_local_users: false         # bool
      ldap_port:                             # port
      ldap_urltype:                          # TCP - Standard | StartTLS | SSL - Encrypted
      ldap_protver:                          # 2 | 3
      ldap_scope:                            # one | subtree
      ldap_basedn:                           # text
      ldap_authcn:                           # text
      ldap_extended_query:                   # text
      ldap_attr_user:                        # text
      ldap_binddn:                           # text
      ldap_bindpw:                           # text
      ldap_read_properties: false            # bool
      ldap_attr_memberof:                    # text
      ldap_sync_memberof: false              # bool
      ldap_sync_memberof_constraint: false   # bool
      ldap_sync_memberof_groups:             # list: group
      ldap_sync_default_groups:              # list: group
      ldap_sync_create_local_users: false    # bool
      case_insensitive_usernames: false      # bool
      otp_length:                            # 6 | 8
      time_window:                           # int 1..
      graceperiod:                           # int 0..
      password_first: false                  # bool
```

## tunables

```yaml
tunables:
  - tunable:                                 # text; required
    value:                                   # text; required
    description:                             # text
    uuid:                                    # UUID
```

## git_backup

Plugin: os-git-backup

```yaml
git_backup:
  enabled: false                             # bool
  url:                                       # text
  branch: master                             # text
  force_push: false                          # bool
  privkey:                                   # text
  user:                                      # text
  password:                                  # text
```

## nextcloud_backup

Plugin: os-nextcloud-backup

```yaml
nextcloud_backup:
  enabled: false                             # bool
  url:                                       # text
  user:                                      # text
  password:                                  # text
  password_encryption:                       # text
  backupdir: OPNsense-Backup                 # text
  strategy: false                            # bool
  addhostname: true                          # bool
  numdays:                                   # int 1..
  numbackups:                                # int 1..
```

## sftp_backup

Plugin: os-sftp-backup

```yaml
sftp_backup:
  enabled: false                             # bool
  url:                                       # text
  privkey:                                   # text
  password:                                  # text
  backupcount: 60                            # int 0..
  prefixhostname: false                      # bool
```

## certs

```yaml
certs:
  ca:
    - refid:                                 # text
      description:                           # text; required
      crt:                                   # PEM; required
      prv:                                   # PEM
      serial:                                # int
      caref:                                 # certificate
      uuid:                                  # UUID
  cert:
    - refid:                                 # text
      description:                           # text; required
      caref:                                 # certificate
      crt:                                   # PEM; required
      csr:                                   # PEM
      prv:                                   # PEM
      uuid:                                  # UUID
  crl:
    - refid:                                 # text
      description:                           # text; required
      caref:                                 # certificate; required
      crlmethod: existing                    # existing
      text:                                  # PEM; required
  settings:
    store_intermediate_certs: false          # bool
    install_crls: false                      # bool
    fetch_crls: false                        # bool
    enable_legacy_sect: true                 # bool
    enable_config_constraints: false         # bool
    cipher_string:                           # list: text
    ciphersuites:                            # list: text
    signature_algorithms:                    # list: ECDSA+SHA256 | ECDSA+SHA384 | ECDSA+SHA512 | ed25519:ed448 | rsa_pss_pss_sha256 | rsa_pss_pss_sha384 | rsa_pss_pss_sha512 | rsa_pss_rsae_sha256 | rsa_pss_rsae_sha384 | rsa_pss_rsae_sha512 | RSA+SHA256 | RSA+SHA384 | RSA+SHA512 | ECDSA+SHA224 | RSA+SHA224
    groups:                                  # list: text
    min_protocol:                            # TLSv1 | TLSv1.1 | TLSv1.2 | TLSv1.3
    min_protocol_dtls:                       # DTLSv1 | DTLSv1.2
```

## interfaces

```yaml
interfaces:
  wan:                                       # wan, lan, opt1, opt2, ...
    if:                                      # text; required
    description:                             # text
    enabled: true                            # bool
    lock: false                              # bool
    blockpriv: false                         # bool
    blockbogons: false                       # bool
    spoofmac:                                # MAC address
    promisc: false                           # bool
    media:                                   # text
    mediaopt:                                # text
    mtu:                                     # int 576..65535
    mss:                                     # int 576..65535
    gateway_interface: false                 # bool
    hw_settings_overwrite: false             # bool
    disablechecksumoffloading: false         # bool
    disablesegmentationoffloading: false     # bool
    disablelargereceiveoffloading: false     # bool
    disablevlanhwfilter:                     # 0 | 1 | 2
    ipaddr:                                  # address | dhcp | pppoe | ppp | pptp | l2tp
    subnet:                                  # int 1..32
    gateway:                                 # gateway
    alias_address:                           # IPv4 address
    alias_subnet:                            # int 1..32
    dhcprejectfrom:                          # list: IPv4 address
    dhcphostname:                            # host name
    dhcphonourmtu: false                     # bool
    dhcpvlanprio:                            # 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7
    dhcp_send_options:                       # list: option
    dhcp_request_options:                    # list: option
    ipaddrv6:                                # address | dhcp6 | linklocal | slaac | 6rd | 6to4 | idassoc6 | track6 | pppoev6
    subnetv6:                                # int 1..128
    gatewayv6:                               # gateway
    dhcp6_ia_pd_len:                         # int -1..128
    dhcp6prefixonly: false                   # bool
    dhcp6_request_dns: true                  # bool
    dhcp6_information_only: false            # bool
    dhcp6_ia_pd_send_hint: false             # bool
    dhcp6_rapid_commit: false                # bool
    dhcp6_prefix_id:                         # int 0..
    dhcp6_ifid:                              # int 0..
    dhcp6_assoc_pd:                          # int 0..
    dhcp6vlanprio:                           # 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7
    dhcp6_send_options:                      # list: option
    dhcp6_request_options:                   # list: option
    prefix_6rd:                              # IPv6 address or network
    gateway_6rd:                             # IPv4 address
    prefix_6rd_v4plen:                       # int 0..32
    prefix_6rd_v4addr:                       # IPv4 address
    track6_interface:                        # interface
    track6_prefix_id:                        # int 0..
    track6_ifid:                             # int 0..
    track6_prefix_range:                     # int 0..
    track6_assoc_pd:                         # int 0..
    dhcpd6track6allowoverride: false         # bool
```

## interface_groups

```yaml
interface_groups:
  - ifname:                                  # text; required
    members:                                 # list: interface; required
    nogroup: false                           # bool
    sequence: 0                              # int 0..9999
    description:                             # text
    uuid:                                    # UUID
```

## interface_settings

```yaml
interface_settings:
  disablechecksumoffloading: true            # bool
  disablesegmentationoffloading: true        # bool
  disablelargereceiveoffloading: true        # bool
  disablevlanhwfilter: 2                     # 0 | 1 | 2
  disableipv6: false                         # bool
  dhcp6_norelease: false                     # bool
  dhcp6_debug: false                         # bool
  dhcp6_duid:                                # text
  dhcp6_ratimeout: 10                        # int
```

## vlans

```yaml
vlans:
  - if:                                      # device; required
    tag:                                     # int 1..4094; required
    pcp: 0                                   # 1 | 0 | 2 | 3 | 4 | 5 | 6 | 7
    proto:                                   # 802.1q | 802.1ad
    description:                             # text
    vlanif:                                  # text; required
    uuid:                                    # UUID
```

## laggs

```yaml
laggs:
  - laggif:                                  # text; required
    members:                                 # list: device; required
    primary_member:                          # device
    proto: lacp                              # none | lacp | failover | fec | loadbalance | roundrobin
    lacp_fast_timeout: false                 # bool
    use_flowid:                              # "" | 1 | 0
    lagghash:                                # list: l2 | l3 | l4
    lacp_strict:                             # "" | 1 | 0
    mtu:                                     # int 576..65535
    description:                             # text
    uuid:                                    # UUID
```

## bridges

```yaml
bridges:
  - bridgeif:                                # text; required
    members:                                 # list: interface; required
    linklocal: false                         # bool
    enablestp: false                         # bool
    proto: rstp                              # rstp | stp
    stp:                                     # list: interface
    maxage:                                  # int 6..40
    fwdelay:                                 # int 4..30
    holdcnt:                                 # int 1..10
    maxaddr:                                 # int 1..
    timeout:                                 # int 0..
    span:                                    # interface
    edge:                                    # list: interface
    autoedge:                                # list: interface
    ptp:                                     # list: interface
    autoptp:                                 # list: interface
    static:                                  # list: interface
    private:                                 # list: interface
    description:                             # text
    uuid:                                    # UUID
```

## ppps

```yaml
ppps:
  - type:                                    # ppp | pppoe | pptp | l2tp; required
    ptpid:                                   # int 0..
    if:                                      # text
    ports:                                   # list: device
    username:                                # text
    password:                                # text
    description:                             # text
    ondemand: false                          # bool
    idletimeout:                             # int 0..
    provider:                                # host name
    hostuniq:                                # text
    localip:                                 # list: IPv4 address
    subnet:                                  # list: int
    gateway:                                 # list: IPv4 address
    remotenet:                               # list: IPv4 address
    initstr:                                 # text
    simpin:                                  # text
    pin_wait:                                # int 0..
    apn:                                     # text
    apnum:                                   # int 1..
    phone:                                   # text
    connect_timeout:                         # int 0..
    shortseq: false                          # bool
    acfcomp: false                           # bool
    protocomp: false                         # bool
    vjcomp: false                            # bool
    tcpmssfix: false                         # bool
    bandwidth:                               # list: int
    mtu:                                     # list: int
    mru:                                     # list: int
    mrru:                                    # list: int
```

## gifs

```yaml
gifs:
  - local_interface:                         # interface or <interface>_vip<vhid>
    local_address:                           # address
    gifif:                                   # text; required
    remote_addr:                             # address; required
    tunnel_local_addr:                       # address
    tunnel_remote_addr:                      # address
    tunnel_remote_net: 32                    # int 1..128
    description:                             # text
    link1: false                             # bool
    link2: false                             # bool
    noclamp: false                           # bool
    uuid:                                    # UUID
```

## gres

```yaml
gres:
  - local_interface:                         # interface or <interface>_vip<vhid>
    local_address:                           # address
    greif:                                   # text; required
    remote_addr:                             # address; required
    tunnel_local_addr:                       # address
    tunnel_remote_addr:                      # address
    tunnel_remote_net: 32                    # int 1..128
    description:                             # text
    uuid:                                    # UUID
```

## vxlans

```yaml
vxlans:
  - device_id:                               # int 1..; automatic
    vxlanid:                                 # int 0..16777215; required
    vxlanlocal:                              # address; required
    vxlanlocalport:                          # port
    vxlanremote:                             # address
    vxlanremoteport:                         # port
    vxlangroup:                              # address
    vxlandev:                                # interface
    uuid:                                    # UUID
```

## loopbacks

```yaml
loopbacks:
  - device_id:                               # int 1..; automatic
    description:                             # text; required
    uuid:                                    # UUID
```

## taps

```yaml
taps:
  - device_id:                               # int 1..; automatic
    description:                             # text; required
    uuid:                                    # UUID
```

## wireless

```yaml
wireless:
  - if:                                      # text; required
    mode: bss                                # bss | adhoc | hostap
    description:                             # text
    cloneif:                                 # text; required
    use_common: false                        # bool
    standard: auto                           # auto | 11a | 11b | fh | turboA | turboG | sturbo | 11na | 11ng | 11acg | 11ac
    pureg: false                             # bool
    puren: false                             # bool
    protmode: off                            # off | cts | rtscts
    txpower:                                 # int 0..99
    channel:                                 # int 1..999
    diversity:                               # 0 | 1
    txantenna:                               # 0 | 1 | 2
    rxantenna:                               # 0 | 1 | 2
    regdomain:                               # apac | apac2 | apac3 | debug | etsi | etsi2 | etsi3 | fcc | fcc3 | fcc4 | gz901 | japan | korea | none | row | sr9 | taiwan | xc900m | xr9
    regcountry:                              # wireless_countries in opnsense_reference/options.json
    reglocation:                             # indoor | outdoor | anywhere
    ssid:                                    # text
    wme: false                               # bool
    hidessid: false                          # bool
    auth_server_addr:                        # address
    auth_server_port:                        # int 1..65535
    auth_server_shared_secret:               # text
    auth_server_port2:                       # int 1..65535
    auth_server_shared_secret2:              # text
    apbridge: false                          # bool
    rsn_preauth: false                       # bool
    uuid:                                    # UUID
    wep:
      enabled: false                         # bool
      keys:                                  # list: WEP key
    wpa:
      enabled: false                         # bool
      auth_algs: 1                           # 1 | 2 | 3
      wpa_mode: 1                            # 1 | 2 | 3
      wpa_key_mgmt: WPA-PSK                  # WPA-PSK | WPA-EAP | WPA-PSK WPA-EAP
      wpa_eap_method: PEAP                   # PEAP | TLS | TTLS
      wpa_eap_p2_auth: MD5                   # MD5 | MSCHAPv2
      wpa_eap_cacertref:                     # certificate
      wpa_eap_cltcertref:                    # certificate
      wpa_pairwise: CCMP TKIP                # CCMP TKIP | CCMP | TKIP
      wpa_group_rekey:                       # int 1..9999
      wpa_gmk_rekey:                         # int 1..9999
      identity:                              # text
      passphrase:                            # text
      wpa_strict_rekey: false                # bool
      ieee8021x: false                       # bool
```

## neighbors

```yaml
neighbors:
  - etheraddr:                               # MAC address; required
    ipaddress:                               # address; required
    description:                             # text
    uuid:                                    # UUID
```

## virtualip

```yaml
virtualip:
  - interface:                               # interface; required
    mode: ipalias                            # ipalias | carp | proxyarp
    address:                                 # address; required
    prefix:                                  # int 0..128
    gateway:                                 # address
    noexpand: false                          # bool
    nobind: false                            # bool
    password:                                # text
    vhid:                                    # int 1..255
    advbase: 1                               # int 1..254
    advskew: 0                               # int 0..254
    peer:                                    # IPv4 address
    peer6:                                   # IPv6 address
    nosync: false                            # bool
    description:                             # text
    uuid:                                    # UUID
```

## hasync

```yaml
hasync:
  disablepreempt: false                      # bool
  disconnectppps: false                      # bool
  pfsyncinterface:                           # interface
  pfsyncpeerip:                              # address
  pfsyncversion: 1500                        # 1301 | 1400 | 1500
  pfsyncdefer: false                         # bool
  synchronizetoip:                           # text
  verifypeer: false                          # bool
  username:                                  # text
  password:                                  # text
  syncitems:                                 # list: aliases | apcupsd | authservers | bind | caddy | captiveportal | categories | certs | cloudflared | cron | ddclient | dhcpd | dhcpdv6 | dhcrelay | dnsforwarder | dnsresolver | freeradius | haproxy | hostwatch | ifgroups | ipsec | kea | lb | lvtemplate | mdns-repeater | monit | nat | ndpproxy | netflector | netsnmp | nginx | nrpe | ntpd | openconnectvpn | opendns | openvpn | postfix | proxysso | qemuguestagent | quagga | radvd | remotebackup | rules | schedules | shaper | squid | ssh | staticroutes | stunnel | suricata | sysctl | syslog | syslog-ng | taygavpn | tincvpn | turnserver | users | virtualip | webgui | wireguard | wol | zabbixagent
```

## gateways

```yaml
gateways:
  - enabled: true                            # bool
    name:                                    # text; required
    description:                             # text
    interface: wan                           # interface
    ipprotocol: inet                         # inet | inet6
    gateway:                                 # text
    defaultgw: false                         # bool
    fargw: false                             # bool
    monitor_disable: true                    # bool
    monitor_noroute: false                   # bool
    monitor_killstates: false                # bool
    monitor_killstates_priority: false       # bool
    monitor:                                 # text
    force_down: false                        # bool
    nosync: false                            # bool
    priority: 255                            # int 0..255
    weight: 1                                # int 1..10
    latencylow:                              # int 1..
    latencyhigh:                             # int 1..
    losslow:                                 # int 1..99
    losshigh:                                # int 1..100
    interval:                                # int 1..
    time_period:                             # int 1..
    loss_interval:                           # int 1..
    data_length:                             # int 0..
    uuid:                                    # UUID
```

## gateway_groups

```yaml
gateway_groups:
  - name:                                    # text; required
    tier2:                                   # list: gateway
    tier3:                                   # list: gateway
    tier4:                                   # list: gateway
    tier5:                                   # list: gateway
    tier1:                                   # list: gateway
    trigger: down                            # down | downloss | downlatency | downlosslatency
    poolopts:                                # "" | round-robin | round-robin sticky-address
    description:                             # text
    uuid:                                    # UUID
```

## staticroutes

```yaml
staticroutes:
  - network:                                 # network; required
    gateway:                                 # gateway; required
    description:                             # text
    enabled: true                            # bool
    uuid:                                    # UUID
```

## categories

```yaml
categories:
  - name:                                    # text; required
    auto: false                              # bool
    color:                                   # text
    uuid:                                    # UUID
```

## aliases

```yaml
aliases:
  - enabled: true                            # bool
    name:                                    # text; required
    type:                                    # host | network | port | url | urltable | urljson | geoip | networkgroup | mac | asn | dynipv6host | authgroup | internal | external; required
    path_expression:                         # text
    proto:                                   # list: IPv4 | IPv6
    interface:                               # interface
    counters: false                          # bool
    updatefreq:                              # number
    content:                                 # list: depends on type
    password:                                # text
    username:                                # text
    authtype:                                # Basic | Bearer | Header
    expire:                                  # int 60..999999999
    categories:                              # list: name of a category
    description:                             # text
    uuid:                                    # UUID
```

## geoip

```yaml
geoip:
  url:                                       # URL
```

## schedules

```yaml
schedules:
  - name:                                    # text; required
    description:                             # text
    schedlabel:                              # text
    timerange:
      - position:                            # list: 1 | 2 | 3 | 4 | 5 | 6 | 7
        month:                               # list: int
        day:                                 # list: int
        hour:                                # text; required
        rangedescr:                          # text
```

## nat

```yaml
nat:
  outbound_mode: automatic                   # automatic | hybrid | advanced | disabled
  outbound_rules:
    - enabled: true                          # bool
      nonat: false                           # bool
      nosync: false                          # bool
      sequence: 1                            # int 1..999999; automatic
      interface:                             # interface; required
      ipprotocol: inet                       # inet | inet6
      protocol: any                          # protocols in opnsense_reference/options.json
      target:                                # network, interface or alias
      target_port:                           # port, range or alias
      poolopts:                              # round-robin | round-robin sticky-address | random | random sticky-address | source-hash | bitmask
      poolopts_sourcehashkey:                # text
      staticnatport: false                   # bool
      log: false                             # bool
      categories:                            # list: name of a category
      tag:                                   # text
      tagged:                                # text
      endpoint_independent: false            # bool
      description:                           # text
      uuid:                                  # UUID
      source:
        network: any                         # network, interface or alias
        invert: false                        # bool
        port:                                # port, range or alias
      destination:
        network: any                         # network, interface or alias
        invert: false                        # bool
        port:                                # port, range or alias
  one_to_one:
    - enabled: true                          # bool
      log: false                             # bool
      sequence: 1                            # int 1..999999; automatic
      interface:                             # interface; required
      type: binat                            # binat | nat
      external:                              # address or network; required
      natreflection:                         # "" | enable | disable
      categories:                            # list: name of a category
      description:                           # text
      uuid:                                  # UUID
      source:
        network:                             # network, interface or alias; required
        invert: false                        # bool
      destination:
        network: any                         # network, interface or alias
        invert: false                        # bool
  npt:
    - enabled: true                          # bool
      log: false                             # bool
      sequence: 1                            # int 1..999999; automatic
      interface:                             # interface; required
      trackif:                               # interface
      categories:                            # list: name of a category
      description:                           # text
      uuid:                                  # UUID
      source:
        network:                             # IPv6 address or network; required
      destination:
        network:                             # IPv6 address or network
  port_forwards:
    - sequence:                              # int 1..999999; automatic
      enabled: true                          # bool
      nordr: false                           # bool
      interface:                             # list: interface; required
      ipprotocol:                            # inet | inet6 | inet46
      protocol:                              # protocols in opnsense_reference/options.json
      target:                                # network, interface or alias
      local_port:                            # port or alias
      poolopts:                              # round-robin | round-robin sticky-address | random | random sticky-address | source-hash | bitmask
      log: false                             # bool
      categories:                            # list: category
      description:                           # text
      tag:                                   # text
      tagged:                                # text
      nosync: false                          # bool
      natreflection:                         # purenat | disable
      pass:                                  # pass | rule
      uuid:                                  # UUID
      source:
        network:                             # network, interface or alias
        port:                                # port, range or alias
        invert: false                        # bool
      destination:
        network:                             # network, interface or alias; required
        port:                                # port, range or alias
        invert: false                        # bool
```

## filter

```yaml
filter:
  rules:
    - enabled: true                          # bool
      statetype: keep                        # keep | sloppy | modulate | synproxy | none
      state_policy:                          # if-bound | floating
      sequence: 1                            # int 1..999999; automatic
      action: pass                           # pass | block | reject
      quick: true                            # bool
      interfacenot: false                    # bool
      interface:                             # list: interface
      received_on_not: false                 # bool
      received_on:                           # list: interface
      direction: in                          # in | out | any
      ipprotocol: inet                       # inet | inet6 | inet46
      protocol: any                          # protocols in opnsense_reference/options.json
      icmptype:                              # list: echoreq | echorep | unreach | redir | routeradv | routersol | timex | paramprob | timereq | timerep | photuris | squench | althost | inforeq | inforep | maskreq | maskrep | trace | dataconv | mobredir | ipv6-where | ipv6-here | mobregreq | mobregrep | skip
      icmp6type:                             # list: 1 | 2 | 3 | 4 | 128 | 129 | 130 | 131 | 132 | 133 | 134 | 135 | 136 | 137 | 138 | 139 | 140 | 200 | 201
      divert_to:                             # text
      gateway:                               # gateway
      replyto:                               # gateway
      disablereplyto: false                  # bool
      log: false                             # bool
      allowopts: false                       # bool
      nosync: false                          # bool
      nopfsync: false                        # bool
      statetimeout:                          # int 1..2147483647
      udp_first:                             # int 1..2147483647
      udp_multiple:                          # int 1..2147483647
      udp_single:                            # int 1..2147483647
      max_src_nodes:                         # int 1..2147483647
      max_src_states:                        # int 1..2147483647
      max_src_conn:                          # int 1..2147483647
      max:                                   # int 1..2147483647
      max_src_conn_rate:                     # int 1..4294967
      max_src_conn_rates:                    # int 1..2147483647
      max_pkt_rate_number:                   # int 1..4294967
      max_pkt_rate_seconds:                  # int 1..2147483647
      overload:                              # name of an alias
      adaptivestart:                         # int 0..2147483647
      adaptiveend:                           # int 0..2147483647
      prio:                                  # 1 | 0 | 2 | 3 | 4 | 5 | 6 | 7
      set_prio:                              # 1 | 0 | 2 | 3 | 4 | 5 | 6 | 7
      set_prio_low:                          # 1 | 0 | 2 | 3 | 4 | 5 | 6 | 7
      tag:                                   # text
      tagged:                                # text
      tcpflags1:                             # list: syn | ack | fin | rst | psh | urg | ece | cwr
      tcpflags2:                             # list: syn | ack | fin | rst | psh | urg | ece | cwr
      tcpflags_any: false                    # bool
      categories:                            # list: name of a category
      sched:                                 # schedule
      tos:                                   # lowdelay | critical | inetcontrol | netcontrol | throughput | reliability | ef | af11 | af12 | af13 | af21 | af22 | af23 | af31 | af32 | af33 | af41 | af42 | af43 | cs0 | cs1 | cs2 | cs3 | cs4 | cs5 | cs6 | cs7
      shaper1:                               # name of a pipe or queue
      shaper2:                               # name of a pipe or queue
      description:                           # text
      uuid:                                  # UUID
      source:
        network: [any]                       # list: network, interface or alias
        invert: false                        # bool
        port:                                # port, range or alias
      destination:
        network: [any]                       # list: network, interface or alias
        invert: false                        # bool
        port:                                # port, range or alias
```

## trafficshaper

```yaml
trafficshaper:
  pipes:
    - number:                                # int 1..65535; automatic
      enabled: true                          # bool
      bandwidth:                             # int 1..; required
      bandwidth_metric: Kbit                 # bit | Kbit | Mbit | Gbit
      queue:                                 # int 2..100
      mask: none                             # none | src-ip | dst-ip | src-ip6 | dst-ip6
      buckets:                               # int 1..65535
      scheduler:                             # fifo | rr | qfq | fq_codel | fq_pie
      codel_enable: false                    # bool
      codel_target:                          # int 1..10000
      codel_interval:                        # int 1..10000
      codel_ecn_enable: false                # bool
      pie_enable: false                      # bool
      fqcodel_quantum:                       # int 1..65535
      fqcodel_limit:                         # int 1..65535
      fqcodel_flows:                         # int 1..65535
      delay:                                 # int 1..3000
      description:                           # text; required
      uuid:                                  # UUID
  queues:
    - number:                                # int 1..65535; automatic
      enabled: true                          # bool
      pipe:                                  # name of a pipe; required
      weight: 100                            # int 1..100
      mask: none                             # none | src-ip | dst-ip | src-ip6 | dst-ip6
      buckets:                               # int 1..65535
      codel_enable: false                    # bool
      codel_target:                          # int 1..10000
      codel_interval:                        # int 1..10000
      codel_ecn_enable: false                # bool
      pie_enable: false                      # bool
      description:                           # text; required
      uuid:                                  # UUID
  rules:
    - enabled: true                          # bool
      sequence:                              # int 1..1000000; automatic
      interface:                             # interface; required
      interface2:                            # interface
      proto: ip                              # ip | ip4 | ip6 | udp | tcp | tcp_ack | tcp_ack_not | icmp | ipv6-icmp | igmp | esp | ah | gre
      iplen:                                 # int 2..65535
      source: [any]                          # list: address or network
      source_not: false                      # bool
      src_port: any                          # port, range
      destination: [any]                     # list: address or network
      destination_not: false                 # bool
      dst_port: any                          # port, range
      dscp:                                  # list: be | ef | af11 | af12 | af13 | af21 | af22 | af23 | af31 | af32 | af33 | af41 | af42 | af43 | cs1 | cs2 | cs3 | cs4 | cs5 | cs6 | cs7
      direction:                             # in | out
      target:                                # name of a pipe or queue; required
      description:                           # text
      uuid:                                  # UUID
```

## unbound

```yaml
unbound:
  enabled: false                             # bool
  port: 53                                   # port
  stats: false                               # bool
  active_interface:                          # list: interface
  dnssec: false                              # bool
  dns64: false                               # bool
  dns64prefix:                               # IPv6 network
  noarecords: false                          # bool
  regdhcp: false                             # bool
  regdhcpdomain:                             # text
  regdhcpstatic: false                       # bool
  noreglladdr6: false                        # bool
  noregrecords: false                        # bool
  txtsupport: false                          # bool
  cacheflush: false                          # bool
  safesearch_providers:                      # list: google | duckduckgo | bing | youtube | pixabay | ecosia
  local_zone_type: transparent               # transparent | always_nxdomain | always_refuse | always_transparent | deny | inform | inform_deny | nodefault | refuse | static | typetransparent
  outgoing_interface:                        # list: interface
  enable_wpad: false                         # bool
  acl_default_action: allow                  # allow | deny | refuse
  forwarding: false                          # bool
  advanced:
    hideidentity: false                      # bool
    hideversion: false                       # bool
    prefetch: false                          # bool
    prefetchkey: false                       # bool
    dnssecstripped: false                    # bool
    belownxdomain: true                      # bool
    aggressivensec: true                     # bool
    serveexpired: false                      # bool
    serveexpiredreplyttl:                    # number
    serveexpiredttl:                         # number
    serveexpiredttlreset: false              # bool
    serveexpiredclienttimeout:               # number
    qnameminstrict: false                    # bool
    extendedstatistics: false                # bool
    logqueries: false                        # bool
    logreplies: false                        # bool
    logtagqueryreply: false                  # bool
    logservfail: false                       # bool
    loglocalactions: false                   # bool
    logverbosity: 1                          # 0 | 1 | 2 | 3 | 4 | 5
    valloglevel: 0                           # 0 | 1 | 2
    privatedomain:                           # list: text
    privateaddress: [0.0.0.0/8, 10.0.0.0/8, 100.64.0.0/10, 169.254.0.0/16, 172.16.0.0/12, 192.0.2.0/24, 192.168.0.0/16, 198.18.0.0/15, 198.51.100.0/24, 203.0.113.0/24, 233.252.0.0/24, "::1/128", "2001:db8::/32", "fc00::/8", "fd00::/8", "fe80::/10"] # list: address or network
    insecuredomain:                          # list: text
    msgcachesize:                            # text
    rrsetcachesize:                          # text
    outgoingnumtcp:                          # number
    incomingnumtcp:                          # number
    numqueriesperthread:                     # number
    outgoingrange:                           # number
    jostletimeout:                           # number
    discardtimeout:                          # number
    cachemaxttl:                             # number
    cachemaxnegativettl:                     # number
    cacheminttl:                             # number
    infrahostttl:                            # number
    infrakeepprobing: false                  # bool
    infracachenumhosts:                      # number
    unwantedreplythreshold:                  # number
  acls:
    - enabled: true                          # bool
      name:                                  # text; required
      action: allow                          # allow | deny | refuse | allow_snoop | deny_non_local | refuse_non_local
      networks:                              # list: network; required
      description:                           # text
      uuid:                                  # UUID
  dnsbl:
    - enabled: true                          # bool
      type:                                  # list: ag | el | ep | nac | sb | yy | hgz001 | hgz002 | hgz003 | hgz005 | hgz007 | oisd0 | oisd1 | oisd2 | hgz011 | hgz009 | hgz010 | hgz014 | hgz015 | hgz016 | hgz017 | hgz018 | hgz019 | hgz022 | hgz004 | hgz006 | hgz008 | hgz012 | hgz013 | hgz020 | hgz021
      lists:                                 # list: text
      allowlists:                            # list: text
      blocklists:                            # list: text
      wildcards:                             # list: text
      source_nets:                           # list: address or network
      address:                               # IPv4 address
      nxdomain: false                        # bool
      cache_ttl: 72000                       # int
      description:                           # text; required
      uuid:                                  # UUID
  dots:
    - enabled: true                          # bool
      type: dot                              # dot | forward
      domain:                                # host name
      server:                                # address; required
      port:                                  # port
      verify:                                # host name
      forward_tcp_upstream: false            # bool
      forward_first: false                   # bool
      description:                           # text
      uuid:                                  # UUID
  hosts:
    - enabled: true                          # bool
      hostname:                              # host name
      domain:                                # text; required
      rr: A                                  # A | AAAA | MX | TXT
      mxprio:                                # int
      mx:                                    # host name
      ttl:                                   # int 0..2147483647
      server:                                # address
      txtdata:                               # text
      addptr: true                           # bool
      description:                           # text
      uuid:                                  # UUID
  aliases:
    - enabled: true                          # bool
      host:                                  # name of a host; required
      hostname:                              # host name
      domain:                                # text
      description:                           # text
      uuid:                                  # UUID
```

## dnsmasq

```yaml
dnsmasq:
  enabled: false                             # bool
  regdhcp: false                             # bool
  regdhcpstatic: false                       # bool
  dhcpfirst: false                           # bool
  strict_order: false                        # bool
  domain_needed: false                       # bool
  no_private_reverse: false                  # bool
  no_resolv: false                           # bool
  log_queries: false                         # bool
  no_hosts: false                            # bool
  expand_hosts: false                        # bool
  strictbind: false                          # bool
  dnssec: false                              # bool
  regdhcpdomain:                             # host name
  interface:                                 # list: interface
  port:                                      # int 0..65535
  dns_forward_max:                           # int 0..
  cache_size:                                # int 0..
  local_ttl:                                 # int 0..
  add_mac:                                   # standard | base64 | text
  add_subnet: false                          # bool
  strip_subnet: false                        # bool
  no_ident: true                             # bool
  dhcp:
    no_interface:                            # list: interface
    fqdn: true                               # bool
    domain:                                  # host name
    local: true                              # bool
    lease_max:                               # int 0..
    authoritative: false                     # bool
    default_fw_rules: true                   # bool
    reply_delay:                             # int 0..60
    enable_ra: false                         # bool
    host_ping: true                          # bool
    nosync: false                            # bool
    log_dhcp: false                          # bool
    log_quiet: false                         # bool
  hosts:
    - host:                                  # host name
      domain:                                # host name
      local: false                           # bool
      ip:                                    # list: address
      cnames:                                # list: host name
      client_id:                             # text
      hwaddr:                                # list: MAC address
      lease_time:                            # int
      ignore: false                          # bool
      set_tag:                               # name of a dhcp_tags
      description:                           # text
      comments:                              # text
      aliases:                               # list: host name
      uuid:                                  # UUID
  domainoverrides:
    - sequence: 1                            # int 1..99999; automatic
      domain:                                # host name; required
      ipset:                                 # name of an alias
      srcip:                                 # address
      port:                                  # port
      ip:                                    # address
      description:                           # text
      uuid:                                  # UUID
  dhcp_tags:
    - tag:                                   # text; required
      uuid:                                  # UUID
  dhcp_ranges:
    - interface:                             # interface
      set_tag:                               # name of a dhcp_tags
      start_addr:                            # address; required
      end_addr:                              # address
      subnet_mask:                           # IPv4 address
      constructor:                           # interface
      mode:                                  # list: static
      prefix_len:                            # int 1..64
      lease_time:                            # int
      domain_type: range                     # interface | range
      domain:                                # host name
      nosync: false                          # bool
      ra_mode:                               # list: ra-only | slaac | ra-names | ra-stateless | ra-advrouter | off-link
      ra_priority:                           # high | low
      ra_mtu:                                # int
      ra_interval:                           # int
      ra_router_lifetime:                    # int
      description:                           # text
      uuid:                                  # UUID
  dhcp_options:
    - type: set                              # set | match
      option:                                # DHCP option number
      option6:                               # DHCP option number
      interface:                             # interface
      tag:                                   # list: name of a dhcp_tags
      set_tag:                               # name of a dhcp_tags
      value:                                 # text
      force: false                           # bool
      description:                           # text
      uuid:                                  # UUID
  dhcp_boot:
    - interface:                             # interface
      tag:                                   # list: name of a dhcp_tags
      filename:                              # text; required
      servername:                            # text
      address:                               # text
      description:                           # text
      uuid:                                  # UUID
```

## kea

```yaml
kea:
  dhcp4:
    enabled: false                           # bool
    manual_config: false                     # bool
    interfaces:                              # list: interface
    service_sockets_max_retries:             # int 0..
    service_sockets_retry_wait_time:         # int 0..
    valid_lifetime: 4000                     # int 0..
    decline_probation_period:                # int 0..
    fwrules: true                            # bool
    dhcp_socket_type: raw                    # udp | raw
    compatibility:                           # list: exclude-first-last-24 | ignore-dhcp-server-identifier | ignore-rai-link-selection | lenient-option-parsing
    lexpire:
      hold_reclaimed_time:                   # int 0..
      reclaim_timer_wait_time:               # int 1..
      flush_reclaimed_timer_wait_time:       # int 0..
      max_reclaim_time:                      # int 0..
      max_reclaim_leases:                    # int 0..
      unwarned_reclaim_cycles:               # int 0..
    ha:
      enabled: false                         # bool
      this_server_name:                      # text
      max_unacked_clients: 2                 # int 0..65535
    subnets:
      - interface:                           # interface
        match_code:                          # DHCP option number
        match_encoding:                      # hex | ipv4-address | ipv6-address | uint8 | uint16 | uint32 | int32 | boolean | string | fqdn
        match_data:                          # depends on the encoding
        subnet_id:                           # int 1..4294967294; automatic
        subnet:                              # IPv4 network; required
        valid_lifetime:                      # int 0..
        next_server:                         # IPv4 address
        server_hostname:                     # text
        boot_file_name:                      # text
        option_data_autocollect: false       # bool
        options:                             # list: name of an option
        match_client_id: true                # bool
        allocator:                           # iterative | random | flq
        pools:                               # list: range or network
        ping_check: false                    # bool
        ddns_forward_zone:                   # host name
        ddns_reverse_zone:                   # host name
        ddns_qualifying_suffix:              # host name
        ddns_dns_server:                     # address
        ddns_dns_port:                       # port
        ddns_domain_key_name:                # text
        ddns_domain_key_secret:              # Base64
        ddns_domain_key_algorithm:           # hmac-md5 | hmac-sha1 | hmac-sha224 | hmac-sha256 | hmac-sha384 | hmac-sha512
        ddns_override_no_update: false       # bool
        ddns_override_client_update: false   # bool
        ddns_update_on_renew: false          # bool
        ddns_conflict_resolution_mode:       # no-check-with-dhcid | check-exists-with-dhcid | no-check-without-dhcid
        description:                         # text
        uuid:                                # UUID
        option_data:
          domain_name_servers:               # list: IPv4 address
          domain_search:                     # list: host name
          routers:                           # list: IPv4 address
          static_routes:                     # text
          classless_static_route:            # list: text
          domain_name:                       # host name
          ntp_servers:                       # list: IPv4 address
          time_servers:                      # list: IPv4 address
          tftp_server_name:                  # text
          boot_file_name:                    # text
          v6_only_preferred:                 # int 300..
          v4_dnr:                            # text
    reservations:
      - subnet:                              # name of a subnet4; required
        ip_address:                          # IPv4 address
        hw_address:                          # MAC address
        client_id:                           # text
        hostname:                            # host name
        description:                         # text
        next_server:                         # IPv4 address
        server_hostname:                     # text
        boot_file_name:                      # text
        options:                             # list: name of an option
        uuid:                                # UUID
        option_data:
          domain_name_servers:               # list: IPv4 address
          domain_search:                     # list: host name
          routers:                           # list: IPv4 address
          static_routes:                     # text
          classless_static_route:            # list: text
          domain_name:                       # host name
          ntp_servers:                       # list: IPv4 address
          time_servers:                      # list: IPv4 address
          tftp_server_name:                  # text
          boot_file_name:                    # text
    options:
      - code:                                # DHCP option number; required
        encoding: hex                        # hex | ipv4-address | ipv6-address | uint8 | uint16 | uint32 | int32 | boolean | string | fqdn
        data:                                # depends on the encoding; required
        force: false                         # bool
        match_code:                          # DHCP option number
        match_encoding:                      # hex | ipv4-address | ipv6-address | uint8 | uint16 | uint32 | int32 | boolean | string | fqdn
        match_data:                          # depends on the encoding
        description:                         # text; required
        uuid:                                # UUID
    ha_peers:
      - name:                                # text; required
        role: primary                        # primary | standby
        url:                                 # URL; required
        uuid:                                # UUID
  dhcp6:
    enabled: false                           # bool
    manual_config: false                     # bool
    interfaces:                              # list: interface
    service_sockets_max_retries:             # int 0..
    service_sockets_retry_wait_time:         # int 0..
    valid_lifetime: 4000                     # int 0..
    decline_probation_period:                # int 0..
    mac_sources: [ipv6-link-local]           # list: duid | ipv6-link-local | client-link-addr-option | remote-id | docsis-cmts | docsis-modem
    fwrules: true                            # bool
    lexpire:
      hold_reclaimed_time:                   # int 0..
      reclaim_timer_wait_time:               # int 1..
      flush_reclaimed_timer_wait_time:       # int 0..
      max_reclaim_time:                      # int 0..
      max_reclaim_leases:                    # int 0..
      unwarned_reclaim_cycles:               # int 0..
    ha:
      enabled: false                         # bool
      this_server_name:                      # text
      max_unacked_clients: 2                 # int 0..65535
    subnets:
      - subnet_id:                           # int 1..4294967294; automatic
        subnet:                              # IPv6 network
        valid_lifetime:                      # int 0..
        allocator:                           # iterative | random | flq
        pd_allocator:                        # iterative | random | flq
        option_data_autocollect: false       # bool
        options:                             # list: name of an option
        pools:                               # list: range or network
        interface:                           # interface; required
        dynamic_prefix: false                # bool
        ddns_forward_zone:                   # host name
        ddns_reverse_zone:                   # host name
        ddns_qualifying_suffix:              # host name
        ddns_dns_server:                     # address
        ddns_dns_port:                       # port
        ddns_domain_key_name:                # text
        ddns_domain_key_secret:              # Base64
        ddns_domain_key_algorithm:           # hmac-md5 | hmac-sha1 | hmac-sha224 | hmac-sha256 | hmac-sha384 | hmac-sha512
        ddns_override_no_update: false       # bool
        ddns_override_client_update: false   # bool
        ddns_update_on_renew: false          # bool
        ddns_conflict_resolution_mode:       # no-check-with-dhcid | check-exists-with-dhcid | no-check-without-dhcid
        description:                         # text
        uuid:                                # UUID
        option_data:
          dns_servers:                       # list: IPv6 address
          domain_search:                     # list: host name
          v6_dnr:                            # text
    reservations:
      - subnet:                              # name of a subnet6; required
        ip_address:                          # IPv6 address
        prefix:                              # IPv6 network
        duid:                                # text
        hw_address:                          # MAC address
        hostname:                            # host name
        domain_search:                       # list: host name
        options:                             # list: name of an option
        description:                         # text
        uuid:                                # UUID
    options:
      - code:                                # DHCP option number; required
        encoding: hex                        # hex | ipv4-address | ipv6-address | uint8 | uint16 | uint32 | int32 | boolean | string | fqdn
        data:                                # depends on the encoding; required
        force: false                         # bool
        match_code:                          # DHCP option number
        match_encoding:                      # hex | ipv4-address | ipv6-address | uint8 | uint16 | uint32 | int32 | boolean | string | fqdn
        match_data:                          # depends on the encoding
        description:                         # text; required
        uuid:                                # UUID
    pd_pools:
      - subnet:                              # name of a subnet6; required
        prefix:                              # IPv6 address
        prefix_len:                          # int 1..128
        delegated_len: 64                    # int 1..128
        description:                         # text
        uuid:                                # UUID
    ha_peers:
      - name:                                # text; required
        role: primary                        # primary | standby
        url:                                 # URL; required
        uuid:                                # UUID
  ddns:
    enabled: false                           # bool
    manual_config: false                     # bool
    server_ip: 127.0.0.1                     # IPv4 address
    server_port: 53001                       # port
  ctrl_agent:
    enabled: false                           # bool
    http_host: 127.0.0.1                     # IPv4 address
    http_port: 8000                          # port
```

## dhcrelay

```yaml
dhcrelay:
  relays:
    - enabled: false                         # bool
      interface:                             # interface; required
      destination:                           # name of a destinations; required
      agent_info: false                      # bool
      circuit_id:                            # text
      remote_id:                             # text
      carp_depend_on:                        # address of a virtual IP
      uuid:                                  # UUID
  destinations:
    - name:                                  # text; required
      server:                                # list: address; required
      uuid:                                  # UUID
```

## radvd

```yaml
radvd:
  - enabled: true                            # bool
    interface:                               # interface; required
    base6_interface:                         # interface
    mode: stateless                          # router | unmanaged | managed | assist | stateless
    deprecate_prefix:                        # on | off
    remove_adv_on_exit:                      # on | off
    remove_route:                            # on | off
    routes:                                  # list: IPv6 network
    rdnss:                                   # list: IPv6 address
    dnssl:                                   # list: host name
    dns: true                                # bool
    min_rtr_adv_interval: 200                # int 3..
    max_rtr_adv_interval: 600                # int 4..1800
    adv_dnssl_lifetime:                      # int 1..4294967295
    adv_default_lifetime:                    # int
    adv_link_mtu:                            # int 1280..65535
    adv_preferred_lifetime:                  # int 1..4294967295
    adv_ra_src_address:                      # address of a virtual IP
    adv_rdnss_lifetime:                      # int 1..4294967295
    adv_route_lifetime:                      # int 1..4294967295
    adv_valid_lifetime:                      # int 1..4294967295
    adv_default_preference: medium           # low | medium | high
    nat64prefix:                             # IPv6 network
    nat64prefix_lifetime:                    # int 1..4294967295
    adv_cur_hop_limit: 64                    # int 0..255
    uuid:                                    # UUID
```

## ntpd

```yaml
ntpd:
  interface:                                 # list: interface
  clientmode: false                          # bool
  orphan:                                    # int 0..15
  maxclock:                                  # int 2..99
  logpeer: false                             # bool
  logsys: false                              # bool
  clockstats: false                          # bool
  loopstats: false                           # bool
  peerstats: false                           # bool
  statsgraph: false                          # bool
  kod: false                                 # bool
  limited: false                             # bool
  nomodify: false                            # bool
  nopeer: false                              # bool
  notrap: false                              # bool
  noserve: false                             # bool
  query: false                               # bool
  custom_options:                            # text
  leapsec:                                   # text
  servers:
    - address:                               # host name; required
      prefer: false                          # bool
      iburst: false                          # bool
      noselect: false                        # bool
      pool: false                            # bool
```

## openvpn

```yaml
openvpn:
  overwrites:
    - enabled: true                          # bool
      servers:                               # list: OpenVPN server
      common_name:                           # text; required
      block: false                           # bool
      push_reset: false                      # bool
      tunnel_network:                        # IPv4 network
      tunnel_networkv6:                      # IPv6 network
      local_networks:                        # list: address or network
      remote_networks:                       # list: address or network
      route_gateway:                         # address
      redirect_gateway:                      # list: local | autolocal | def1 | bypass-dhcp | bypass-dns | block-local | ipv6 | !ipv4
      register_dns: false                    # bool
      dns_domain:                            # list: host name
      dns_domain_search:                     # list: host name
      dns_servers:                           # list: address
      ntp_servers:                           # list: address
      wins_servers:                          # list: address
      description:                           # text
      uuid:                                  # UUID
  instances:
    - vpnid:                                 # int 1..; automatic
      enabled: true                          # bool
      dev_type: tun                          # tun | tap | ovpn
      verb: 3                                # 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11
      proto: udp                             # udp | udp4 | udp6 | tcp | tcp4 | tcp6
      port:                                  # port
      port_share:                            # address:port
      local:                                 # address
      topology: subnet                       # net30 | p2p | subnet
      remote:                                # list: host:port
      role: server                           # client | server
      server:                                # network
      server_ipv6:                           # network
      nopool: false                          # bool
      bridge_gateway:                        # address or network
      bridge_pool:                           # text
      route:                                 # list: address or network
      push_route:                            # list: address or network
      push_excluded_routes:                  # list: address or network
      cert:                                  # certificate
      crl:                                   # certificate
      ca:                                    # certificate
      cert_depth:                            # 1 | 2 | 3 | 4 | 5
      remote_cert_tls: false                 # bool
      verify_client_cert: require            # none | require
      use_ocsp: false                        # bool
      auth:                                  # BLAKE2b512 | BLAKE2s256 | MD4 | MD5 | MD5-SHA1 | RIPEMD160 | SHA1 | SHA224 | SHA256 | SHA3-224 | SHA3-256 | SHA3-384 | SHA3-512 | SHA384 | SHA512 | SHA512-224 | SHA512-256 | SHAKE128 | SHAKE256 | whirlpool | none
      data_ciphers:                          # list: AES-128-GCM | AES-192-GCM | AES-256-GCM | CHACHA20-POLY1305 | AES-128-CBC | AES-192-CBC | AES-256-CBC | AES-128-CFB | AES-192-CFB | AES-256-CFB | AES-128-CFB1 | AES-192-CFB1 | AES-256-CFB1 | AES-128-CFB8 | AES-192-CFB8 | AES-256-CFB8 | AES-128-OFB | AES-192-OFB | AES-256-OFB
      data_ciphers_fallback:                 # AES-128-GCM | AES-192-GCM | AES-256-GCM | CHACHA20-POLY1305 | AES-128-CBC | AES-192-CBC | AES-256-CBC | AES-128-CFB | AES-192-CFB | AES-256-CFB | AES-128-CFB1 | AES-192-CFB1 | AES-256-CFB1 | AES-128-CFB8 | AES-192-CFB8 | AES-256-CFB8 | AES-128-OFB | AES-192-OFB | AES-256-OFB
      tls_key:                               # name of a StaticKey
      authmode:                              # list: authentication server
      local_group:                           # group
      various_flags:                         # list: block-ipv6 | client-to-client | duplicate-cn | float | passtos | persist-remote-ip | remote-random | route-noexec | route-nopull | explicit-exit-notify | fast-io
      various_push_flags:                    # list: block-ipv6 | block-outside-dns | register-dns | explicit-exit-notify
      push_inactive:                         # int
      username_as_common_name: false         # bool
      strictusercn: 0                        # 0 | 1 | 2
      username:                              # text
      password:                              # text
      maxclients:                            # int 1..
      keepalive_interval:                    # int 0..
      keepalive_timeout:                     # int 1..
      reneg_sec:                             # int 0..
      auth_gen_token:                        # int 0..
      auth_gen_token_renewal:                # int 0..
      auth_gen_token_secret:                 # text
      provision_exclusive: false             # bool
      redirect_gateway:                      # list: local | autolocal | def1 | bypass-dhcp | bypass-dns | block-local | ipv6 | !ipv4
      route_metric:                          # int 0..65535
      register_dns: false                    # bool
      dns_domain:                            # list: host name
      dns_domain_search:                     # list: host name
      dns_servers:                           # list: address
      ntp_servers:                           # list: address
      tun_mtu:                               # int 60..65535
      fragment:                              # int 0..65528
      mssfix: false                          # bool
      carp_depend_on:                        # address of a virtual IP
      description:                           # text
      compress_migrate: false                # bool
      ifconfig_pool_persist: false           # bool
      http_proxy:                            # address:port
      verify_x509_name:                      # text
      uuid:                                  # UUID
  static_keys:
    - mode: crypt                            # auth | crypt | crypt-v2
      key:                                   # text; required
      description:                           # text; required
      uuid:                                  # UUID
```

## ipsec

```yaml
ipsec:
  enabled: false                             # bool
  preferred_oldsa: false                     # bool
  disablevpnrules: false                     # bool
  passthrough_networks:                      # list: address or network
  user_source:                               # list: authentication server
  local_group:                               # group
  charon:
    max_ikev1_exchanges:                     # int 0..65536
    threads: 16                              # int 1..65536
    ikesa_table_size: 32                     # int 1..65536
    ikesa_table_segments: 4                  # int 1..65536
    init_limit_half_open: 1000               # int 1..65536
    ignore_acquire_ts: true                  # bool
    install_routes: false                    # bool
    cisco_unity: false                       # bool
    make_before_break: false                 # bool
    retransmit_tries:                        # int
    retransmit_timeout:                      # number
    retransmit_base:                         # number
    retransmit_jitter:                       # int
    retransmit_limit:                        # int
    reqid_base:                              # int
    retry_initiate_interval: 30              # int 0..
    syslog:
      daemon:
        ike_name: true                       # bool
        log_level: false                     # bool
        app: 1                               # -1 | 0 | 1 | 2 | 3 | 4
        asn: 1                               # -1 | 0 | 1 | 2 | 3 | 4
        cfg: 1                               # -1 | 0 | 1 | 2 | 3 | 4
        chd: 1                               # -1 | 0 | 1 | 2 | 3 | 4
        dmn: 1                               # -1 | 0 | 1 | 2 | 3 | 4
        enc: 1                               # -1 | 0 | 1 | 2 | 3 | 4
        esp: 1                               # -1 | 0 | 1 | 2 | 3 | 4
        ike: 1                               # -1 | 0 | 1 | 2 | 3 | 4
        imc: 1                               # -1 | 0 | 1 | 2 | 3 | 4
        imv: 1                               # -1 | 0 | 1 | 2 | 3 | 4
        job: 1                               # -1 | 0 | 1 | 2 | 3 | 4
        knl: 1                               # -1 | 0 | 1 | 2 | 3 | 4
        lib: 1                               # -1 | 0 | 1 | 2 | 3 | 4
        mgr: 1                               # -1 | 0 | 1 | 2 | 3 | 4
        net: 1                               # -1 | 0 | 1 | 2 | 3 | 4
        pts: 1                               # -1 | 0 | 1 | 2 | 3 | 4
        tls: 1                               # -1 | 0 | 1 | 2 | 3 | 4
        tnc: 1                               # -1 | 0 | 1 | 2 | 3 | 4
    plugins:
      attr:
        subnet:                              # list: network
        split_include:                       # list: network
        x_28674:                             # text
        x_28675:                             # text
        x_28672:                             # text
        x_28673: false                       # bool
        x_28679:                             # 1 | 2 | 5 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 28 | 29 | 30 | 31
        dns:                                 # list: address
        nbns:                                # list: address
      eap_radius:
        servers:                             # list: authentication server
        accounting: false                    # bool
        class_group: false                   # bool
      xauth_pam:
        pam_service: ipsec                   # text
        session: false                       # bool
        trim_email: true                     # bool
  key_pairs:
    - name:                                  # text; required
      key_type: rsa                          # rsa | ecdsa
      public_key:                            # text; required
      private_key:                           # text
      key_size:                              # int
      key_fingerprint:                       # text
      uuid:                                  # UUID
  pre_shared_keys:
    - ident:                                 # text; required
      remote_ident:                          # text
      key_type: PSK                          # PSK | EAP
      key:                                   # text
      description:                           # text
      uuid:                                  # UUID
  connections:
    - enabled: true                          # bool
      proposals: [default]                   # list: default | aes256-sha256-modp2048 | aes256-sha512-modp2048 | aes128-sha256-modp2048 | aes128-sha512-modp2048 | aes256-sha256-modp4096 | aes256-sha512-modp4096 | aes256-sha256-ecp521 | aes256-sha512-ecp521 | aes256-sha1-modp2048 | aes192-sha1-modp2048 | aes128-sha1-modp2048 | aes256-sha1-modp4096 | aes256-sha1-ecp521 | aes256-sha256-modp1024 | aes256-sha512-modp1024 | aes256-sha256-modp1536 | aes128-sha256-modp1536 | aes256gcm16-sha256-modp1536 | aes256-sha1 | aes256-sha256 | null | aes256gcm16-sha256-modp2048 | aes256gcm16-sha512-modp2048 | aes256gcm16-sha256-ecp521 | aes256gcm16-sha512-ecp521 | aes256gcm16-sha256-x25519 | aes256gcm16-sha512-x25519 | aes256gcm16-sha256-x448 | aes256gcm16-sha512-x448 | aes128gcm16-sha256-modp2048 | aes128gcm16-sha512-modp2048 | aes128gcm16-sha256-ecp521 | aes128gcm16-sha512-ecp521 | aes128gcm16-sha256-x25519 | aes128gcm16-sha512-x25519 | aes128gcm16-sha256-x448 | aes128gcm16-sha512-x448 | chacha20poly1305-sha256-x25519 | chacha20poly1305-sha384-x25519 | chacha20poly1305-sha512-x25519 | chacha20poly1305-sha256-x448 | chacha20poly1305-sha384-x448 | chacha20poly1305-sha512-x448
      unique: no                             # no | never | keep | replace
      aggressive: false                      # bool
      version: 2                             # 0 | 1 | 2
      mobike: true                           # bool
      local_addrs:                           # list: address, network or host name
      local_port:                            # "" | 4500
      remote_addrs:                          # list: address, network or host name
      remote_port:                           # "" | 4500
      encap: false                           # bool
      reauth_time:                           # int 0..500000
      rekey_time:                            # int 0..500000
      over_time:                             # int 0..500000
      dpd_delay:                             # int 0..500000
      dpd_timeout:                           # int 0..500000
      pools:                                 # list: pool
      send_certreq: true                     # bool
      send_cert:                             # ifasked | never | always
      keyingtries:                           # int 0..1000
      description:                           # text; required
      uuid:                                  # UUID
  locals:
    - enabled: true                          # bool
      connection:                            # name of a Connection; required
      round: 0                               # int 0..10
      auth: psk                              # psk | pubkey | eap-tls | eap-mschapv2 | xauth-pam | eap-radius
      id:                                    # text
      eap_id:                                # text
      certs:                                 # list: certificate
      pubkeys:                               # list: name of a keyPair
      description:                           # text
      uuid:                                  # UUID
  remotes:
    - enabled: true                          # bool
      connection:                            # name of a Connection; required
      round: 0                               # int 0..10
      auth: psk                              # psk | pubkey | eap-tls | eap-mschapv2 | xauth-pam | eap-radius
      id:                                    # text
      eap_id:                                # text
      groups:                                # list: group
      certs:                                 # list: certificate
      cacerts:                               # list: certificate
      pubkeys:                               # list: name of a keyPair
      description:                           # text
      uuid:                                  # UUID
  children:
    - enabled: true                          # bool
      connection:                            # name of a Connection; required
      reqid:                                 # int 1..65535
      esp_proposals: [default]               # list: default | aes256-sha256-modp2048 | aes256-sha512-modp2048 | aes128-sha256-modp2048 | aes128-sha512-modp2048 | aes256-sha256-modp4096 | aes256-sha512-modp4096 | aes256-sha256-ecp521 | aes256-sha512-ecp521 | aes256-sha1-modp2048 | aes192-sha1-modp2048 | aes128-sha1-modp2048 | aes256-sha1-modp4096 | aes256-sha1-ecp521 | aes256-sha256-modp1024 | aes256-sha512-modp1024 | aes256-sha256-modp1536 | aes128-sha256-modp1536 | aes256gcm16-sha256-modp1536 | aes256-sha1 | aes256-sha256 | null | aes256gcm16-modp2048 | aes256gcm16-ecp521 | aes256gcm16-x25519 | aes256gcm16-x448 | aes128gcm16-modp2048 | aes128gcm16-ecp521 | aes128gcm16-x25519 | aes128gcm16-x448 | aes256gcm16 | chacha20poly1305-x25519 | chacha20poly1305-x448 | chacha20poly1305
      sha256_96: false                       # bool
      start_action: start                    # none | trap|start | route | start | trap
      close_action: none                     # none | trap | start
      dpd_action: clear                      # clear | trap | start
      mode: tunnel                           # tunnel | transport | pass | drop
      policies: true                         # bool
      local_ts:                              # list: address or network
      remote_ts:                             # list: address or network
      rekey_time: 3600                       # int 0..500000
      replay_window:                         # int 0..32
      description:                           # text
      uuid:                                  # UUID
  pools:
    - enabled: true                          # bool
      name:                                  # text; required
      addrs:                                 # network; required
      dns:                                   # list: address
      uuid:                                  # UUID
  vtis:
    - enabled: true                          # bool
      reqid:                                 # int 1..65535; required
      local:                                 # address
      remote:                                # address
      tunnel_local:                          # address; required
      tunnel_remote:                         # address; required
      tunnel_local2:                         # address
      tunnel_remote2:                        # address
      skip_fw: false                         # bool
      description:                           # text
      uuid:                                  # UUID
  spds:
    - enabled: true                          # bool
      protocol: esp                          # esp | ah
      reqid:                                 # int 1..65535
      connection_child:                      # name of a child
      source:                                # address or network; required
      destination:                           # address or network
      description:                           # text
      uuid:                                  # UUID
```

## wireguard

```yaml
wireguard:
  enabled: false                             # bool
  servers:
    - enabled: true                          # bool
      name:                                  # text; required
      instance:                              # int 0..; automatic
      pubkey:                                # Base64
      privkey:                               # Base64; required
      port:                                  # port
      mtu:                                   # int 1..9300
      dns:                                   # list: address
      tunneladdress:                         # list: network
      disableroutes: false                   # bool
      gateway:                               # address
      carp_depend_on:                        # address of a virtual IP
      peers:                                 # list: name of a client
      debug: false                           # bool
      endpoint:                              # text
      peer_dns:                              # text
      allowed_ips:                           # text
      uuid:                                  # UUID
  clients:
    - enabled: true                          # bool
      name:                                  # text; required
      pubkey:                                # Base64; required
      psk:                                   # Base64
      tunneladdress:                         # list: network; required
      serveraddress:                         # host name
      serverport:                            # port
      keepalive:                             # int 1..65535
      privkey:                               # Base64
      uuid:                                  # UUID
```

## syslog

```yaml
syslog:
  enabled: true                              # bool
  loglocal: true                             # bool
  maxpreserve: 31                            # int
  maxfilesize:                               # int
  nologdefaultblock: false                   # bool
  nologdefaultpass: false                    # bool
  nologbogons: false                         # bool
  nologprivatenets: false                    # bool
  logoutboundnat: false                      # bool
  nologlighttpd: false                       # bool
  destinations:
    - enabled: true                          # bool
      transport: udp4                        # udp4 | tcp4 | udp6 | tcp6 | tls4 | tls6
      program:                               # list: text
      level:                                 # list: debug | info | notice | warn | err | crit | alert | emerg
      facility:                              # list: kern | user | mail | daemon | auth | syslog | lpr | news | uucp | cron | authpriv | ftp | ntp | security | console | local0 | local1 | local2 | local3 | local4 | local5 | local6 | local7
      hostname:                              # host name; required
      certificate:                           # certificate
      port: 514                              # port
      rfc5424: false                         # bool
      suppress: false                        # bool
      description:                           # text
      uuid:                                  # UUID
```

## cron

```yaml
cron:
  - enabled: true                            # bool
    minutes: 0                               # text
    hours: 0                                 # text
    days: "*"                                # text
    months: "*"                              # text
    weekdays: "*"                            # text
    who: root                                # text
    command:                                 # text; required
    parameters:                              # text
    description:                             # text; required
    uuid:                                    # UUID
```

## monit

```yaml
monit:
  enabled: false                             # bool
  interval: 120                              # int 1..3600
  startdelay: 120                            # int 0..86400
  mailserver: [127.0.0.1]                    # list: host name
  port: 25                                   # int 0..65535
  username:                                  # text
  password:                                  # text
  ssl: false                                 # bool
  sslversion: auto                           # auto | tlsv1 | tlsv11 | tlsv12 | tlsv13
  sslverify: true                            # bool
  logfile:                                   # text
  statefile:                                 # text
  eventqueue_path:                           # text
  eventqueue_slots:                          # int
  httpd_enabled: false                       # bool
  httpd_username: root                       # text
  httpd_password:                            # text
  httpd_port: 2812                           # int 1..65535
  httpd_allow:                               # list: text
  mmonit_url:                                # text
  mmonit_timeout: 5                          # int 1..86400
  mmonit_register_credentials: true          # bool
  alerts:
    - enabled: false                         # bool
      recipient: "root@localhost.local"      # email address
      noton: false                           # bool
      events:                                # list: action | checksum | bytein | byteout | connection | content | data | exec | fsflags | gid | icmp | instance | invalid | link | nonexist | packetin | packetout | permission | pid | ppid | resource | saturation | size | speed | status | timeout | timestamp | uid | uptime
      format:                                # text
      reminder:                              # int 0..86400
      description:                           # text
      uuid:                                  # UUID
  services:
    - enabled: false                         # bool
      name:                                  # text; required
      description:                           # text
      type:                                  # process | file | fifo | filesystem | directory | host | system | custom | network; required
      pidfile:                               # text
      match:                                 # text
      path:                                  # text
      timeout: 300                           # int 1..86400
      starttimeout: 30                       # int 0..86400
      address:                               # host name
      interface:                             # interface
      start:                                 # text
      stop:                                  # text
      tests:                                 # list: name of a test
      depends:                               # list: name of a service
      polltime:                              # text
      invertpolltime: false                  # bool
      uuid:                                  # UUID
  tests:
    - name:                                  # text; required
      type: Custom                           # Existence | SystemResource | ProcessResource | ProcessDiskIO | FileChecksum | Timestamp | FileSize | FileContent | FilesystemMountFlags | SpaceUsage | InodeUsage | DiskIO | Permisssion | UID | GID | PID | PPID | Uptime | ProgramStatus | NetworkInterface | NetworkPing | Connection | Custom
      condition:                             # text; required
      action:                                # alert | restart | start | stop | exec | unmonitor; required
      path:                                  # text
      uuid:                                  # UUID
```

## netflow

```yaml
netflow:
  collect: false                             # bool
  active_timeout: 1800                       # int 1..86400
  inactive_timeout: 15                       # int 1..86400
  capture:
    interfaces:                              # list: interface
    egress_only:                             # list: interface
    version: v9                              # v5 | v9
    targets:                                 # list: address:port
```

## system_health

```yaml
system_health:
  enabled: true                              # bool
```

## hostwatch

```yaml
hostwatch:
  enabled: true                              # bool
  promisc: false                             # bool
  verbose: false                             # bool
  skip_nets:                                 # list: address or network
  expire4_interval:                          # int 3600..
  expire6_interval:                          # int 3600..
  interface:                                 # list: interface
```

## qemu_guest_agent

Plugin: os-qemu-guest-agent

```yaml
qemu_guest_agent:
  enabled: true                              # bool
  log_debug: false                           # bool
  disabled_rpcs:                             # list: guest-exec | guest-exec-status | guest-file-close | guest-file-flush | guest-file-open | guest-file-read | guest-file-seek | guest-file-write | guest-fsfreeze-freeze | guest-fsfreeze-freeze-list | guest-fsfreeze-status | guest-fsfreeze-thaw | guest-fstrim | guest-get-fsinfo | guest-get-host-name | guest-get-memory-block-info | guest-get-memory-blocks | guest-get-osinfo | guest-get-time | guest-get-timezone | guest-get-users | guest-get-vcpus | guest-info | guest-network-get-interfaces | guest-ping | guest-set-memory-blocks | guest-set-time | guest-set-user-password | guest-set-vcpus | guest-shutdown | guest-suspend-disk | guest-suspend-hybrid | guest-suspend-ram | guest-sync | guest-sync-delimited
```

## zabbix_agent

Plugin: os-zabbix8-agent, os-zabbix74-agent, os-zabbix7-agent, os-zabbix6-agent

```yaml
zabbix_agent:
  hostname: Zabbix agent                     # text
  enabled: false                             # bool
  server_list: [127.0.0.1]                   # list: text
  listen_port: 10050                         # int 1024..65535
  listen_ip: [0.0.0.0]                       # list: address
  source_ip:                                 # address
  listen_backlog:                            # int 0..2147483647
  syslog_enable: false                       # bool
  log_file_size: 100                         # int 1..5000
  debug_level: val_3                         # val_0 | val_1 | val_2 | val_3 | val_4 | val_5
  sudo_root: false                           # bool
  start_agents: 3                            # int 0..20
  buffer_send: 5                             # int 1..3600
  buffer_size: 100                           # int 1..10000
  max_lines_per_second: 100                  # int 1..10000
  timeout: 3                                 # int 1..30
  enable_active_checks: true                 # bool
  active_check_servers:                      # list: text
  refresh_active_checks: 120                 # int 10..3600
  enable_remote_commands: false              # bool
  log_remote_commands: false                 # bool
  encryption: false                          # bool
  encryption_identity:                       # text
  encryption_psk:                            # text
  userparameters:
    - enabled: true                          # bool
      key:                                   # text; required
      command:                               # text; required
      accept_params: false                   # bool
      uuid:                                  # UUID
  aliases:
    - enabled: true                          # bool
      key:                                   # text; required
      source_key:                            # text; required
      accept_params: false                   # bool
      uuid:                                  # UUID
```

## chrony

Plugin: os-chrony

```yaml
chrony:
  enabled: false                             # bool
  port: 323                                  # port
  ntsclient: false                           # bool
  ntsnocert: false                           # bool
  peers: [0.opnsense.pool.ntp.org]           # list: host name
  fallbackpeers:                             # host name
  allowednetworks:                           # list: address or network
```

## bind

Plugin: os-bind

```yaml
bind:
  enabled: false                             # bool
  disablev6: false                           # bool
  enablerpz: true                            # bool
  listenv4: [0.0.0.0]                        # list: address or network
  listenv6: ["::"]                           # list: address or network
  querysource:                               # IPv4 address
  querysourcev6:                             # IPv6 address
  transfersource:                            # IPv4 address
  transfersourcev6:                          # IPv6 address
  port: 53530                                # port
  forwarders:                                # list: address
  filteraaaav4: false                        # bool
  filteraaaav6: false                        # bool
  filteraaaaacl:                             # list: address or network
  logsize: 5                                 # int 1..1000
  general_log_level: info                    # critical | error | warning | notice | info | debug | dynamic
  maxcachesize: 80                           # int 1..99
  recursion:                                 # list: name of an acl
  allowtransfer:                             # list: name of an acl
  allowquery:                                # list: name of an acl
  dnssecvalidation: no                       # no | auto
  hidehostname: false                        # bool
  hideversion: false                         # bool
  disableprefetch: false                     # bool
  enableratelimiting: false                  # bool
  ratelimitcount:                            # int 1..1000
  ratelimitexcept: [0.0.0.0, "::"]           # list: address or network
  rndcalgo: hmac-sha256                      # hmac-sha512 | hmac-sha384 | hmac-sha256 | hmac-sha224 | hmac-sha1 | hmac-md5
  rndcsecret:                                # Base64; required
  acls:
    - enabled: true                          # bool
      name:                                  # text; required
      networks:                              # list: address or network; required
      uuid:                                  # UUID
  domains:
    - enabled: true                          # bool
      type: primary                          # primary | secondary | forward
      primaryip:                             # list: address
      forwardserver:                         # list: address
      transferkeyalgo:                       # hmac-sha512 | hmac-sha384 | hmac-sha256 | hmac-sha224 | hmac-sha1 | hmac-md5
      transferkeyname:                       # text
      transferkey:                           # text
      allownotifysecondary:                  # list: address or network
      domainname:                            # text; required
      allowtransfer:                         # list: name of an acl
      allowrndctransfer: false               # bool
      allowquery:                            # list: name of an acl
      allowrndcupdate: true                  # bool
      serial:                                # text
      ttl: 86400                             # int 60..86400
      refresh: 21600                         # int 60..86400
      retry: 3600                            # int 60..86400
      expire: 3542400                        # int 60..10000000
      negative: 3600                         # int 60..86400
      mailadmin: mail.opnsense.localdomain   # text
      dnsserver: opnsense.localdomain        # host name
      uuid:                                  # UUID
  records:
    - enabled: true                          # bool
      domain:                                # name of a domain; required
      name:                                  # text
      type: A                                # A | AAAA | CAA | CNAME | DNAME | DNSKEY | DS | HTTPS | MX | NAPTR | NS | PTR | RP | RRSIG | SRV | SSHFP | SVCB | TLSA | TXT
      value:                                 # text; required
      uuid:                                  # UUID
  dnsbl:
    enabled: false                           # bool
    type:                                    # list: aa | ag | bla | blf | blp | ca | el | emd | ep | hpa | hpf | hpp | hup | mw | nc | pt | rw | sa | st | sb | ws | wsu | wse | yy
    whitelists:                              # list: text
    forcesafegoogle: false                   # bool
    forcesafeduckduckgo: false               # bool
    forcesafeyoutube: false                  # bool
    forcestrictbing: false                   # bool
```

## dnscrypt_proxy

Plugin: os-dnscrypt-proxy

```yaml
dnscrypt_proxy:
  enabled: false                             # bool
  listen_addresses: ["0.0.0.0:5353"]         # list: text
  allowprivileged: true                      # bool
  max_clients: 250                           # int 1..10000
  ipv4_servers: true                         # bool
  ipv6_servers: false                        # bool
  dnscrypt_servers: true                     # bool
  doh_servers: true                          # bool
  odoh_servers: false                        # bool
  require_dnssec: false                      # bool
  require_nolog: true                        # bool
  require_nofilter: false                    # bool
  force_tcp: false                           # bool
  proxy:                                     # text
  timeout: 2500                              # int 100..10000
  keepalive: 30                              # int 1..600
  cert_refresh_delay: 240                    # int 1..3600
  dnscrypt_ephemeral_keys: false             # bool
  tls_disable_session_tickets: false         # bool
  fallback_resolver: "9.9.9.9:53"            # text
  block_ipv6: false                          # bool
  cache: true                                # bool
  cache_size: 512                            # int 1..20480
  cache_min_ttl: 600                         # int 1..3600
  cache_max_ttl: 86400                       # int 1..86400
  cache_neg_min_ttl: 60                      # int 1..3600
  cache_neg_max_ttl: 600                     # int 1..86400
  serverlist:                                # list: text
  query_logs: true                           # bool
  disabled_serverlist:                       # list: text
  relaylist:                                 # list: text
  servers:
    - enabled: true                          # bool
      name:                                  # text; required
      stamp:                                 # text; required
      uuid:                                  # UUID
  forwards:
    - enabled: true                          # bool
      domain:                                # host name; required
      dnsserver:                             # host name; required
      uuid:                                  # UUID
  cloaks:
    - enabled: true                          # bool
      name:                                  # text; required
      destination:                           # host name; required
      uuid:                                  # UUID
  whitelists:
    - enabled: true                          # bool
      name:                                  # text; required
      description:                           # text
      uuid:                                  # UUID
  dnsbl:
    enabled: false                           # bool
    type:                                    # list: aa | ag | bla | blf | blp | el | ep | nc | pt | ob | os | on | ons | qf | sa | st | sb | ws | wsu | wse | yy
```

## acme_client

Plugin: os-acme-client

```yaml
acme_client:
  enabled: false                             # bool
  auto_renewal: true                         # bool
  environment: prod                          # prod | stg
  challenge_port: 43580                      # port 1024..65535
  tls_challenge_port: 43581                  # port 1024..65535
  restart_timeout: 600                       # int 10..86400
  log_level: normal                          # normal | extended | debug | debug2 | debug3
  accounts:
    - enabled: true                          # bool
      name:                                  # text; required
      description:                           # text
      email:                                 # email address
      ca: letsencrypt                        # buypass | buypass_test | google | google_test | letsencrypt | letsencrypt_test | sslcom | zerossl | custom
      custom_ca:                             # text
      eab_kid:                               # text
      eab_hmac:                              # text
      key:                                   # text
      uuid:                                  # UUID
  certificates:
    - enabled: true                          # bool
      name:                                  # text; required
      description:                           # text
      alt_names:                             # list: text
      account:                               # name of an account; required
      validation_method:                     # name of a validation; required
      key_length: key_4096                   # key_2048 | key_3072 | key_4096 | key_ec256 | key_ec384
      ocsp: false                            # bool
      profile:                               # text
      restart_actions:                       # list: name of an action
      auto_renewal: true                     # bool
      renew_interval: 60                     # int 0..5000
      aliasmode: none                        # none | automatic | domain | challenge
      domainalias:                           # text
      challengealias:                        # text
      uuid:                                  # UUID
  validations:
    - enabled: true                          # bool
      name:                                  # text; required
      description:                           # text
      method: dns01                          # http01 | dns01 | tlsalpn01
      http_service: opnsense                 # opnsense | haproxy
      http_opn_autodiscovery: true           # bool
      http_opn_interface:                    # interface
      http_opn_ipaddresses:                  # list: text
      tlsalpn_service: acme                  # acme
      tlsalpn_acme_autodiscovery: true       # bool
      tlsalpn_acme_interface:                # interface
      tlsalpn_acme_ipaddresses:              # list: text
      dns_service: dns_freedns               # dns_1984hosting | dns_acmedns | dns_acmeproxy | dns_active24 | dns_ad | dns_ali | dns_kas | dns_arvan | dns_artfiles | dns_aurora | dns_autodns | dns_aws | dns_azure | dns_bhosted | dns_bunny | dns_cloudns | dns_cf | dns_cx | dns_cn | dns_conoha | dns_constellix | dns_cpanel | dns_cyon | dns_ddnss | dns_desec | dns_dgon | dns_da | dns_dnsexit | dns_dnshome | dns_dnsimple | dns_dnsmint | dns_dnsservices | dns_domeneshop | dns_me | dns_dp | dns_doapi | dns_do | dns_dreamhost | dns_duckdns | dns_dyn | dns_dynu | dns_dynv6 | dns_easydns | dns_edgecenter | dns_euserv | dns_exoscale | dns_fornex | dns_freedns | dns_freemyip | dns_gandi_livedns | dns_gcore | dns_gd | dns_gcloud | dns_googledomains | dns_gdnsdk | dns_hetzner | dns_hetznercloud | dns_hexonet | dns_hostingde | dns_hostinger | dns_he | dns_he_ddns | dns_infoblox | dns_infomaniak | dns_internetbs | dns_inwx | dns_ionos | dns_ipv64 | dns_ispconfig | dns_jd | dns_joker | dns_kinghost | dns_knot | dns_leaseweb | dns_lexicon | dns_limacity | dns_linode | dns_linode_v4 | dns_loopia | dns_lua | dns_miab | dns_mijnhost | dns_mydnsjp | dns_myloc | dns_mythic_beasts | dns_namecom | dns_namecheap | dns_namesilo | dns_nederhost | dns_netcup | dns_nic | dns_njalla | dns_nsone | dns_nsupdate | dns_online | dns_openprovider_rest | dns_opnsense | dns_oci | dns_ovh | dns_pdns | dns_pleskxml | dns_pointhq | dns_porkbun | dns_rackspace | dns_rage4 | dns_rcode0 | dns_regru | dns_scaleway | dns_schlundtech | dns_selectel | dns_selfhost | dns_servercow | dns_simply | dns_spaceship | dns_technitium | dns_timeweb | dns_transip | dns_udr | dns_unoeuro | dns_variomedia | dns_vscale | dns_vultr | dns_websupport | dns_wedos | dns_world4you | dns_yandex | dns_zilore | dns_zone | dns_zoneedit | dns_zonomi
      dns_sleep: 0                           # int 0..84600
      dns_active24_api_key:                  # text
      dns_active24_api_secret:               # text
      dns_ad_key:                            # text
      dns_ali_key:                           # text
      dns_ali_secret:                        # text
      dns_autodns_user:                      # text
      dns_autodns_password:                  # text
      dns_autodns_context:                   # text
      dns_aws_id:                            # text
      dns_aws_secret:                        # text
      dns_azuredns_subscriptionid:           # text
      dns_azuredns_tenantid:                 # text
      dns_azuredns_appid:                    # text
      dns_azuredns_clientsecret:             # text
      dns_azuredns_managedidentity: false    # bool
      dns_bhosted_user:                      # text
      dns_bhosted_password:                  # text
      dns_bhosted_ttl:                       # text
      dns_bhosted_sld:                       # text
      dns_bhosted_tld:                       # text
      dns_bunny_api_key:                     # text
      dns_cf_email:                          # text
      dns_cf_key:                            # text
      dns_cf_token:                          # text
      dns_cf_account_id:                     # text
      dns_cf_zone_id:                        # text
      dns_cloudns_auth_id:                   # text
      dns_cloudns_sub_auth_id:               # text
      dns_cloudns_auth_password:             # text
      dns_cx_key:                            # text
      dns_cx_secret:                         # text
      dns_cyon_user:                         # text
      dns_cyon_password:                     # text
      dns_da_key:                            # text
      dns_da_insecure: true                  # bool
      dns_ddnss_token:                       # text
      dns_dgon_key:                          # text
      dns_dnsexit_auth_user:                 # text
      dns_dnsexit_auth_pass:                 # text
      dns_dnsexit_api:                       # text
      dns_dnshome_password:                  # text
      dns_dnshome_subdomain:                 # text
      dns_dnsimple_token:                    # text
      dns_dnsservices_user:                  # text
      dns_dnsservices_password:              # text
      dns_doapi_token:                       # text
      dns_do_pid:                            # text
      dns_do_password:                       # text
      dns_domeneshop_token:                  # text
      dns_domeneshop_secret:                 # text
      dns_dp_id:                             # text
      dns_dp_key:                            # text
      dns_dh_key:                            # text
      dns_duckdns_token:                     # text
      dns_dyn_customer:                      # text
      dns_dyn_user:                          # text
      dns_dyn_password:                      # text
      dns_dynu_clientid:                     # text
      dns_dynu_secret:                       # text
      dns_freedns_user:                      # text
      dns_freedns_password:                  # text
      dns_freemyip_token:                    # text
      dns_fornex_api_key:                    # text
      dns_gandi_livedns_key:                 # text
      dns_gandi_livedns_token:               # text
      dns_gcloud_key:                        # text
      dns_gcore_token:                       # text
      dns_googledomains_access_token:        # text
      dns_googledomains_zone:                # text
      dns_gd_key:                            # text
      dns_gd_secret:                         # text
      dns_hostingde_server:                  # text
      dns_hostingde_api_key:                 # text
      dns_hostinger_token:                   # text
      dns_he_user:                           # text
      dns_he_password:                       # text
      dns_he_ddns_key:                       # text
      dns_infoblox_credentials:              # text
      dns_infoblox_server:                   # text
      dns_inwx_user:                         # text
      dns_inws_password:                     # text
      dns_inwx_password:                     # text
      dns_inwx_shared_secret:                # text
      dns_ionos_prefix:                      # text
      dns_ionos_secret:                      # text
      dns_ipv64_token:                       # text
      dns_ispconfig_user:                    # text
      dns_ispconfig_password:                # text
      dns_ispconfig_api:                     # text
      dns_ispconfig_insecure: true           # bool
      dns_jd_id:                             # text
      dns_jd_region:                         # text
      dns_jd_secret:                         # text
      dns_joker_username:                    # text
      dns_joker_password:                    # text
      dns_kinghost_username:                 # text
      dns_kinghost_password:                 # text
      dns_knot_server:                       # text
      dns_knot_key:                          # text
      dns_lexicon_provider: cloudflare       # aliyun | aurora | auto | azure | cloudflare | cloudns | cloudxns | conoha | constellix | digitalocean | dinahosting | directadmin | dnsimple | dnsmadeeasy | dnspark | dnspod | dreamhost | easydns | easyname | exoscale | gandi | gehirn | glesys | godaddy | googleclouddns | gratisdns | henet | hetzner | hover | infoblox | internetbs | inwx | linode | linode4 | localzone | luadns | memset | namecheap | namesilo | netcup | nfsn | nsone | onapp | online | ovh | plesk | pointhq | powerdns | rackspace | rage4 | route53 | safedns | sakuracloud | softlayer | subreg | transip | vultr | yandex | zeit | zilore | zonomi
      dns_lexicon_user:                      # text
      dns_lexicon_token:                     # text
      dns_limacity_apikey:                   # text
      dns_linode_key:                        # text
      dns_linode_v4_key:                     # text
      dns_loopia_api: "https://api.loopia.se/RPCSERV" # text
      dns_loopia_user:                       # text
      dns_loopia_password:                   # text
      dns_lua_email:                         # text
      dns_lua_key:                           # text
      dns_miab_user:                         # text
      dns_miab_password:                     # text
      dns_miab_server:                       # text
      dns_me_key:                            # text
      dns_me_secret:                         # text
      dns_mydnsjp_masterid:                  # text
      dns_mydnsjp_password:                  # text
      dns_myloc_token:                       # text
      dns_mythic_beasts_key:                 # text
      dns_mythic_beasts_secret:              # text
      dns_namecheap_user:                    # text
      dns_namecheap_api:                     # text
      dns_namecheap_sourceip:                # text
      dns_namecom_user:                      # text
      dns_namecom_token:                     # text
      dns_namesilo_key:                      # text
      dns_nederhost_key:                     # text
      dns_netcup_cid:                        # text
      dns_netcup_key:                        # text
      dns_netcup_pw:                         # text
      dns_njalla_token:                      # text
      dns_nsone_key:                         # text
      dns_nsupdate_server:                   # text
      dns_nsupdate_zone:                     # text
      dns_nsupdate_key:                      # text
      dns_oci_cli_user:                      # text
      dns_oci_cli_tenancy:                   # text
      dns_oci_cli_region:                    # text
      dns_oci_cli_key:                       # text
      dns_online_key:                        # text
      dns_openprovider_rest_username:        # text
      dns_openprovider_rest_password:        # text
      dns_opnsense_host: localhost           # text
      dns_opnsense_port: 443                 # text
      dns_opnsense_key:                      # text
      dns_opnsense_token:                    # text
      dns_opnsense_insecure: false           # bool
      dns_ovh_app_key:                       # text
      dns_ovh_app_secret:                    # text
      dns_ovh_consumer_key:                  # text
      dns_ovh_endpoint:                      # text
      dns_pleskxml_user:                     # text
      dns_pleskxml_pass:                     # text
      dns_pleskxml_uri:                      # text
      dns_pdns_url:                          # text
      dns_pdns_serverid:                     # text
      dns_pdns_token:                        # text
      dns_porkbun_key:                       # text
      dns_porkbun_secret:                    # text
      dns_sl_key:                            # text
      dns_sl_apiver:                         # v1 | v2
      dns_sl_token_lifetime:                 # text
      dns_sl_account_id:                     # text
      dns_sl_project_name:                   # text
      dns_sl_login_name:                     # text
      dns_sl_password:                       # text
      dns_selfhost_apikey:                   # text
      dns_selfhost_map:                      # text
      dns_servercow_username:                # text
      dns_servercow_password:                # text
      dns_simply_api_key:                    # text
      dns_simply_account_name:               # text
      dns_spaceship_api_key:                 # text
      dns_spaceship_api_secret:              # text
      dns_spaceship_root_domain:             # text
      dns_technitium_token:                  # text
      dns_technitium_hostname:               # text
      dns_transip_username:                  # text
      dns_transip_key:                       # text
      dns_transip_token_global_key: false    # bool
      dns_timeweb_token:                     # text
      dns_udr_user:                          # text
      dns_udr_password:                      # text
      dns_uno_key:                           # text
      dns_uno_user:                          # text
      dns_vscale_key:                        # text
      dns_vultr_key:                         # text
      dns_yandex_token:                      # text
      dns_zilore_key:                        # text
      dns_zm_key:                            # text
      dns_gdnsdk_user:                       # text
      dns_gdnsdk_password:                   # text
      dns_acmedns_user:                      # text
      dns_acmedns_password:                  # text
      dns_acmedns_subdomain:                 # text
      dns_acmedns_updateurl:                 # text
      dns_acmedns_baseurl:                   # text
      dns_acmeproxy_endpoint:                # text
      dns_acmeproxy_username:                # text
      dns_acmeproxy_password:                # text
      dns_variomedia_key:                    # text
      dns_schlundtech_user:                  # text
      dns_schlundtech_password:              # text
      dns_easydns_apitoken:                  # text
      dns_easydns_apikey:                    # text
      dns_edgecenter_apikey:                 # text
      dns_euserv_user:                       # text
      dns_euserv_password:                   # text
      dns_leaseweb_key:                      # text
      dns_cn_user:                           # text
      dns_cn_password:                       # text
      dns_arvan_token:                       # text
      dns_artfiles_username:                 # text
      dns_artfiles_password:                 # text
      dns_hetzner_token:                     # text
      dns_hetznercloud_token:                # text
      dns_hexonet_login:                     # text
      dns_hexonet_password:                  # text
      dns_1984hosting_user:                  # text
      dns_1984hosting_password:              # text
      dns_1984hosting_totp_secret:           # text
      dns_kas_login:                         # text
      dns_kas_authdata:                      # text
      dns_kas_authtype: plain                # plain | sha1
      dns_dnsmint_api_key:                   # text
      dns_desec_token:                       # text
      dns_desec_name:                        # text
      dns_infomaniak_token:                  # text
      dns_zone_username:                     # text
      dns_zone_key:                          # text
      dns_dynv6_token:                       # text
      dns_cpanel_user:                       # text
      dns_cpanel_token:                      # text
      dns_cpanel_hostname:                   # text
      dns_regru_username:                    # text
      dns_regru_password:                    # text
      dns_nic_username:                      # text
      dns_nic_password:                      # text
      dns_nic_client:                        # text
      dns_nic_secret:                        # text
      dns_websupport_api_key:                # text
      dns_websupport_api_secret:             # text
      dns_wedos_username:                    # text
      dns_wedos_wapipass:                    # text
      dns_world4you_username:                # text
      dns_world4you_password:                # text
      dns_aurora_key:                        # text
      dns_aurora_secret:                     # text
      dns_conoha_user:                       # text
      dns_conoha_password:                   # text
      dns_conoha_tenantid:                   # text
      dns_conoha_idapi: "https://identity.xxxx.conoha.io/v2.0" # text
      dns_constellix_key:                    # text
      dns_constellix_secret:                 # text
      dns_exoscale_key:                      # text
      dns_exoscale_secret:                   # text
      dns_internetbs_key:                    # text
      dns_internetbs_password:               # text
      dns_pointhq_key:                       # text
      dns_pointhq_email:                     # text
      dns_rackspace_user:                    # text
      dns_rackspace_key:                     # text
      dns_rage4_token:                       # text
      dns_rage4_user:                        # text
      dns_rcode0_api_token:                  # text
      dns_rcode0_url: "https://my.rcodezero.at" # text
      dns_rcode0_ttl: 60                     # int 1..86400
      dns_mijnhost_api_key:                  # text
      dns_scaleway_token:                    # text
      dns_zoneedit_id:                       # text
      dns_zoneedit_token:                    # text
      uuid:                                  # UUID
  actions:
    - enabled: true                          # bool
      name:                                  # text; required
      description:                           # text
      type:                                  # configd_restart_gui | configd_restart_haproxy | configd_restart_nginx | configd_reload_caddy | configd_upload_sftp | configd_remote_ssh | acme_fritzbox | acme_panos | acme_proxmoxbs | acme_proxmoxve | acme_ruckus | acme_vault | acme_synology_dsm | acme_truenas | acme_truenas_ws | acme_truenas_websocat | acme_zyxel_gs1900 | acme_unifi | acme_jetkvm | configd_generic; required
      sftp_host:                             # text
      sftp_host_key:                         # text
      sftp_port: 22                          # int 1..65535
      sftp_user:                             # text
      sftp_identity_type:                    # ecdsa | rsa | ed25519
      sftp_remote_path:                      # text
      sftp_chgrp:                            # text
      sftp_chmod:                            # text
      sftp_chmod_key:                        # text
      sftp_modtime: false                    # bool
      sftp_filename_cert:                    # text
      sftp_filename_key:                     # text
      sftp_filename_ca:                      # text
      sftp_filename_fullchain:               # text
      remote_ssh_host:                       # text
      remote_ssh_host_key:                   # text
      remote_ssh_port: 22                    # int 1..65535
      remote_ssh_user:                       # text
      remote_ssh_identity_type:              # ecdsa | rsa | ed25519
      remote_ssh_command:                    # text
      configd:                               # text
      configd_generic_command:               # text
      acme_synology_dsm_hostname:            # host name
      acme_synology_dsm_port: 5000           # port
      acme_synology_dsm_scheme: http         # http | https
      acme_synology_dsm_username:            # text
      acme_synology_dsm_password:            # text
      acme_synology_dsm_create: true         # bool
      acme_synology_dsm_deviceid:            # text
      acme_synology_dsm_devicename:          # text
      acme_synology_dsm_otpcode:             # text
      acme_fritzbox_url:                     # text
      acme_fritzbox_username:                # text
      acme_fritzbox_password:                # text
      acme_panos_username:                   # text
      acme_panos_password:                   # text
      acme_panos_host:                       # text
      acme_proxmoxve_user: root              # text
      acme_proxmoxve_server:                 # text
      acme_proxmoxve_port: 8006              # port
      acme_proxmoxve_nodename:               # text
      acme_proxmoxve_realm: pam              # text
      acme_proxmoxve_tokenid: acme           # text
      acme_proxmoxve_tokenkey:               # text
      acme_proxmoxbs_user: root              # text
      acme_proxmoxbs_server:                 # text
      acme_proxmoxbs_port: 8007              # port
      acme_proxmoxbs_nodename: localhost     # text
      acme_proxmoxbs_realm: pam              # text
      acme_proxmoxbs_tokenid: acme           # text
      acme_proxmoxbs_tokenkey:               # text
      acme_ruckus_host:                      # host name
      acme_ruckus_user:                      # text
      acme_ruckus_pass:                      # text
      acme_truenas_apikey:                   # text
      acme_truenas_hostname: localhost       # host name
      acme_truenas_scheme: http              # http | https
      acme_truenas_ws_apikey:                # text
      acme_truenas_ws_hostname: localhost    # host name
      acme_truenas_ws_protocol: ws           # ws | wss
      acme_truenas_websocat_apikey:          # text
      acme_truenas_websocat_hostname: localhost # host name
      acme_truenas_websocat_protocol: ws     # ws | wss
      acme_truenas_websocat_port: 80         # int 1..65535
      acme_truenas_websocat_update_ftp: no   # no | yes
      acme_truenas_websocat_update_apps: no  # no | yes
      acme_truenasws_apikey:                 # text
      acme_truenasws_hostname: localhost     # host name
      acme_truenasws_protocol: ws            # ws | wss
      acme_unifi_keystore: /usr/local/share/java/unifi/data/keystore # text
      acme_vault_url:                        # text
      acme_vault_prefix: acme                # text
      acme_vault_token:                      # text
      acme_vault_kvv2: true                  # bool
      acme_zyxel_gs1900_host:                # host name
      acme_zyxel_gs1900_user: admin          # text
      acme_zyxel_gs1900_password:            # text
      acme_zyxel_gs1900_insecure: false      # bool
      acme_zyxel_gs1900_reboot: false        # bool
      acme_jetkvm_host:                      # host name
      acme_jetkvm_user: root                 # text
      acme_jetkvm_port: 22                   # port
      acme_jetkvm_reboot: true               # bool
      uuid:                                  # UUID
```

## haproxy

Plugin: os-haproxy

```yaml
haproxy:
  enabled: false                             # bool
  graceful_stop: false                       # bool
  hard_stop_after: 60s                       # text
  close_spread_time:                         # text
  seamless_reload: false                     # bool
  peers:
    enabled: false                           # bool
    name1:                                   # host name
    listen1:                                 # host name
    port1: 1024                              # int 1..65535
    name2:                                   # host name
    listen2:                                 # host name
    port2: 1024                              # int 1..65535
  tuning:
    root: false                              # bool
    max_connections:                         # int 0..10000000
    nbthread: 1                              # int 1..1024
    resolvers_prefer: ipv4                   # ipv4 | ipv6
    ssl_server_verify: ignore                # ignore | required | none
    max_dh_size: 2048                        # int 1024..16384
    buffer_size: 16384                       # int 1024..1048576
    spread_checks: 2                         # int 0..50
    bogus_proxy_enabled: false               # bool
    lua_max_mem: 0                           # int 0..1024
    custom_options:                          # text
    ocsp_update_enabled: false               # bool
    ocsp_update_min_delay: 300               # int 1..86400
    ocsp_update_max_delay: 3600              # int 1..86400
    ssl_defaults_enabled: false              # bool
    ssl_bind_options: [prefer-client-ciphers] # list: no-sslv3 | no-tlsv10 | no-tlsv11 | no-tlsv12 | no-tlsv13 | no-tls-tickets | force-sslv3 | force-tlsv10 | force-tlsv11 | force-tlsv12 | force-tlsv13 | prefer-client-ciphers | strict-sni
    ssl_min_version: TLSv1.2                 # SSLv3 | TLSv1.0 | TLSv1.1 | TLSv1.2 | TLSv1.3
    ssl_max_version:                         # SSLv3 | TLSv1.0 | TLSv1.1 | TLSv1.2 | TLSv1.3
    ssl_cipher_list: "ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305:ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-SHA384:ECDHE-ECDSA-AES128-SHA256" # text
    ssl_cipher_suites: "TLS_AES_128_GCM_SHA256:TLS_AES_256_GCM_SHA384:TLS_CHACHA20_POLY1305_SHA256" # text
    h2_initial_window_size:                  # int 0..10000000
    h2_initial_window_size_outgoing:         # int 0..10000000
    h2_initial_window_size_incoming:         # int 0..10000000
    h2_max_concurrent_streams:               # int 0..10000000
    h2_max_concurrent_streams_outgoing:      # int 0..10000000
    h2_max_concurrent_streams_incoming:      # int 0..10000000
  defaults:
    max_connections:                         # int 0..10000000
    max_connections_servers:                 # int 0..10000000
    timeout_client: 30s                      # text
    timeout_connect: 30s                     # text
    timeout_check:                           # text
    timeout_server: 30s                      # text
    retries: 3                               # int 0..100
    redispatch: x-1                          # x3 | x2 | x1 | x0 | x-1 | x-2 | x-3
    init_addr: [last, libc]                  # list: last | libc | none
    custom_options:                          # text
  logging:
    host: 127.0.0.1                          # text
    facility: local0                         # alert | audit | auth2 | auth | cron2 | cron | daemon | ftp | kern | local0 | local1 | local2 | local3 | local4 | local5 | local6 | local7 | lpr | mail | news | ntp | syslog | user | uucp
    level: info                              # alert | crit | debug | emerg | err | info | notice | warning
    length:                                  # int 64..65535
  stats:
    enabled: false                           # bool
    port: 8822                               # int 1024..65535
    remote_enabled: false                    # bool
    remote_bind:                             # list: text
    auth_enabled: false                      # bool
    users:                                   # list: text
    allowed_users:                           # list: name of an user
    allowed_groups:                          # list: name of a group
    custom_options:                          # text
    prometheus_enabled: false                # bool
    prometheus_bind: ["*:8404"]              # list: text
    prometheus_path: /metrics                # text
  cache:
    enabled: false                           # bool
    total_max_size: 4                        # int 1..4095
    max_age: 60                              # int 1..3600
    max_object_size:                         # int 1..2146435072
    process_vary: false                      # bool
    max_secondary_entries: 10                # int 1..
  frontends:
    - enabled: true                          # bool
      name:                                  # text; required
      description:                           # text
      bind:                                  # list: text; required
      bind_options:                          # text
      mode: http                             # http | ssl | tcp
      default_backend:                       # name of a backend
      ssl_enabled: false                     # bool
      ssl_certificates:                      # list: certificate
      ssl_default_certificate:               # certificate
      ssl_custom_options:                    # text
      ssl_advanced_enabled: false            # bool
      ssl_bind_options: [prefer-client-ciphers] # list: no-sslv3 | no-tlsv10 | no-tlsv11 | no-tlsv12 | no-tlsv13 | no-tls-tickets | force-sslv3 | force-tlsv10 | force-tlsv11 | force-tlsv12 | force-tlsv13 | prefer-client-ciphers | strict-sni
      ssl_min_version: TLSv1.2               # SSLv3 | TLSv1.0 | TLSv1.1 | TLSv1.2 | TLSv1.3
      ssl_max_version:                       # SSLv3 | TLSv1.0 | TLSv1.1 | TLSv1.2 | TLSv1.3
      ssl_cipher_list: "ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305:ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-SHA384:ECDHE-ECDSA-AES128-SHA256" # text
      ssl_cipher_suites: "TLS_AES_128_GCM_SHA256:TLS_AES_256_GCM_SHA384:TLS_CHACHA20_POLY1305_SHA256" # text
      ssl_hsts_enabled: true                 # bool
      ssl_hsts_include_sub_domains: false    # bool
      ssl_hsts_preload: false                # bool
      ssl_hsts_max_age: 15768000             # int 1..1000000000
      ssl_client_auth_enabled: false         # bool
      ssl_client_auth_verify: required       # none | optional | required
      ssl_client_auth_cas:                   # list: certificate
      ssl_client_auth_crls:                  # list: certificate
      basic_auth_enabled: false              # bool
      basic_auth_users:                      # list: name of an user
      basic_auth_groups:                     # list: name of a group
      tuning_max_connections:                # int 0..10000000
      tuning_timeout_client:                 # text
      tuning_timeout_http_req:               # text
      tuning_timeout_http_keep_alive:        # text
      linked_cpu_affinity_rules:             # list: name of a cpu
      tuning_shards:                         # int 2..1000
      logging_dont_log_null: false           # bool
      logging_dont_log_normal: false         # bool
      logging_log_separate_errors: false     # bool
      logging_detailed_log: false            # bool
      logging_socket_stats: false            # bool
      stickiness_pattern:                    # binary | integer | ipv4 | ipv6 | string
      stickiness_data_types:                 # list: bytes_in_cnt | bytes_in_rate | bytes_out_cnt | bytes_out_rate | conn_cnt | conn_cur | conn_rate | glitch_cnt | glitch_rate | gpc | gpc_rate | gpc0 | gpc0_rate | gpc1 | gpc1_rate | gpt | gpt0 | http_err_cnt | http_err_rate | http_fail_cnt | http_fail_rate | http_req_cnt | http_req_rate | server_id | sess_cnt | sess_rate
      stickiness_expire: 30m                 # text
      stickiness_size: 50k                   # text
      stickiness_counter: true               # bool
      stickiness_counter_key: src            # text
      stickiness_length:                     # int 1..16384
      stickiness_conn_rate_period: 10s       # text
      stickiness_sess_rate_period: 10s       # text
      stickiness_http_req_rate_period: 10s   # text
      stickiness_http_err_rate_period: 10s   # text
      stickiness_bytes_in_rate_period: 1m    # text
      stickiness_bytes_out_rate_period: 1m   # text
      stickiness_gpc_elements: 0             # int 0..99
      stickiness_gpc_rate_period: 1m         # text
      stickiness_gpt_elements: 0             # int 0..99
      stickiness_http_fail_rate_period: 1m   # text
      stickiness_glitch_rate_period: 1m      # text
      http2_enabled: true                    # bool
      http2_enabled_nontls: false            # bool
      advertised_protocols: [h2, http11]     # list: h3 | h2 | http11 | http10
      forward_for: false                     # bool
      prometheus_enabled: false              # bool
      prometheus_path: /metrics              # text
      connection_behaviour: http-keep-alive  # http-keep-alive | httpclose | http-server-close
      custom_options:                        # text
      linked_actions:                        # list: name of an action
      linked_errorfiles:                     # list: name of an errorfile
      uuid:                                  # UUID
  backends:
    - enabled: true                          # bool
      name:                                  # text; required
      description:                           # text
      mode: http                             # http | tcp
      algorithm: source                      # source | roundrobin | static-rr | leastconn | uri | random
      random_draws: 2                        # int 2..1000
      proxy_protocol:                        # v1 | v2
      linked_servers:                        # list: name of a server
      linked_fcgi:                           # name of a fcgi
      linked_resolver:                       # name of a resolver
      resolver_opts:                         # list: allow-dup-ip | ignore-weight | prevent-dup-ip
      resolve_prefer:                        # ipv4 | ipv6
      source:                                # text
      health_check_enabled: true             # bool
      health_check:                          # name of a healthcheck
      health_check_log_status: false         # bool
      check_interval:                        # text
      check_down_interval:                   # text
      health_check_fall:                     # int 1..100
      health_check_rise:                     # int 1..100
      linked_mailer:                         # name of a mailer
      health_check_proxy_proto: backend      # backend | enable | disable
      http2_enabled: true                    # bool
      http2_enabled_nontls: false            # bool
      ba_advertised_protocols: [h2, http11]  # list: h2 | http11 | http10
      forward_for: false                     # bool
      forwarded_header: false                # bool
      forwarded_header_parameters:           # list: proto | host | by | by_port | for | for_port
      persistence: sticktable                # sticktable | cookie
      persistence_cookiemode: piggyback      # piggyback | new
      persistence_cookiename: SRVCOOKIE      # text
      persistence_stripquotes: true          # bool
      stickiness_pattern: sourceipv4         # binary | cookievalue | integer | rdpcookie | sourceipv4 | sourceipv6 | string
      stickiness_data_types:                 # list: bytes_in_cnt | bytes_in_rate | bytes_out_cnt | bytes_out_rate | conn_cnt | conn_cur | conn_rate | glitch_cnt | glitch_rate | gpc | gpc_rate | gpc0 | gpc0_rate | gpc1 | gpc1_rate | gpt | gpt0 | http_err_cnt | http_err_rate | http_fail_cnt | http_fail_rate | http_req_cnt | http_req_rate | server_id | sess_cnt | sess_rate
      stickiness_expire: 30m                 # text
      stickiness_size: 50k                   # text
      stickiness_cookiename:                 # text
      stickiness_cookielength:               # int 1..10000
      stickiness_length:                     # int 1..16384
      stickiness_conn_rate_period: 10s       # text
      stickiness_sess_rate_period: 10s       # text
      stickiness_http_req_rate_period: 10s   # text
      stickiness_http_err_rate_period: 10s   # text
      stickiness_bytes_in_rate_period: 1m    # text
      stickiness_bytes_out_rate_period: 1m   # text
      stickiness_gpc_elements: 0             # int 0..99
      stickiness_gpt_elements: 0             # int 0..99
      stickiness_gpc_rate_period: 1m         # text
      stickiness_http_fail_rate_period: 1m   # text
      stickiness_glitch_rate_period: 1m      # text
      basic_auth_enabled: false              # bool
      basic_auth_users:                      # list: name of an user
      basic_auth_groups:                     # list: name of a group
      tuning_timeout_connect:                # text
      tuning_timeout_check:                  # text
      tuning_timeout_server:                 # text
      tuning_retries:                        # int 0..100
      custom_options:                        # text
      tuning_defaultserver:                  # text
      tuning_noport: false                   # bool
      tuning_httpreuse: safe                 # never | safe | aggressive | always
      tuning_caching: false                  # bool
      linked_actions:                        # list: name of an action
      linked_errorfiles:                     # list: name of an errorfile
      uuid:                                  # UUID
  servers:
    - enabled: true                          # bool
      name:                                  # text; required
      description:                           # text
      address:                               # text
      port:                                  # int 1..65535
      checkport:                             # int 1..65535
      mode: active                           # active | backup | disabled
      multiplexer_protocol: unspecified      # unspecified | fcgi | h2 | h1
      type: static                           # static | template | unix
      service_name:                          # text
      number:                                # text
      linked_resolver:                       # name of a resolver
      resolver_opts:                         # list: allow-dup-ip | ignore-weight | prevent-dup-ip
      resolve_prefer:                        # ipv4 | ipv6
      ssl: false                             # bool
      ssl_sni:                               # text
      ssl_sni_expr:                          # text
      ssl_verify: true                       # bool
      ssl_ca:                                # list: certificate
      ssl_crl:                               # certificate
      ssl_client_certificate:                # certificate
      max_connections:                       # int 0..10000000
      weight:                                # int 0..256
      check_interval:                        # text
      check_down_interval:                   # text
      source:                                # text
      advanced:                              # text
      unix_socket:                           # name of a frontend
      uuid:                                  # UUID
  healthchecks:
    - name:                                  # text; required
      description:                           # text
      type: http                             # tcp | http | agent | ldap | mysql | pgsql | redis | smtp | esmtp | ssl
      interval: 2s                           # text
      ssl: nopref                            # nopref | ssl | sslsni | nossl
      ssl_sni:                               # text
      checkport:                             # int 1..65535
      http_method: options                   # options | head | get | put | post | delete | trace
      http_uri: /                            # text
      http_version: http10                   # http10 | http11 | http2
      http_host: localhost                   # text
      http_expression_enabled: false         # bool
      http_expression:                       # status | rstatus | string | rstring
      http_negate: false                     # bool
      http_value:                            # text
      tcp_enabled: false                     # bool
      tcp_send_value:                        # text
      tcp_match_type: string                 # string | rstring | binary
      tcp_negate: false                      # bool
      tcp_match_value:                       # text
      agent_port:                            # int 1..65535
      mysql_user:                            # text
      mysql_post41: false                    # bool
      pgsql_user:                            # text
      smtp_domain:                           # text
      esmtp_domain:                          # text
      uuid:                                  # UUID
  acls:
    - name:                                  # text; required
      description:                           # text
      expression:                            # cust_hdr_beg | cust_hdr_end | cust_hdr | cust_hdr_reg | cust_hdr_sub | hdr_beg | hdr_end | hdr | hdr_reg | hdr_sub | http_auth | http_method | nbsrv | path_beg | path_dir | path_end | path | path_reg | path_sub | quic_enabled | traffic_is_http | traffic_is_ssl | sc_bytes_in_rate | sc_bytes_out_rate | sc_clr_gpc | sc_clr_gpc0 | sc_clr_gpc1 | sc0_clr_gpc0 | sc0_clr_gpc1 | sc1_clr_gpc | sc1_clr_gpc0 | sc1_clr_gpc1 | sc2_clr_gpc | sc2_clr_gpc0 | sc2_clr_gpc1 | sc_conn_cnt | sc_conn_cur | sc_conn_rate | sc_get_gpc | sc_get_gpc0 | sc_get_gpc1 | sc0_get_gpc0 | sc0_get_gpc1 | sc1_get_gpc0 | sc1_get_gpc1 | sc2_get_gpc0 | sc2_get_gpc1 | sc_get_gpt | sc_get_gpt0 | sc0_get_gpt0 | sc1_get_gpt0 | sc2_get_gpt0 | sc_glitch_cnt | sc_glitch_rate | sc_gpc_rate | sc_gpc0_rate | sc_gpc1_rate | sc0_gpc0_rate | sc0_gpc1_rate | sc1_gpc0_rate | sc1_gpc1_rate | sc2_gpc0_rate | sc2_gpc1_rate | sc_http_err_cnt | sc_http_err_rate | sc_http_fail_cnt | sc_http_fail_rate | sc_http_req_cnt | sc_http_req_rate | sc_inc_gpc | sc_inc_gpc0 | sc_inc_gpc1 | sc0_inc_gpc0 | sc0_inc_gpc1 | sc1_inc_gpc0 | sc1_inc_gpc1 | sc2_inc_gpc0 | sc2_inc_gpc1 | sc_sess_cnt | sc_sess_rate | src | src_bytes_in_rate | src_bytes_out_rate | src_clr_gpc | src_clr_gpc0 | src_clr_gpc1 | src_conn_cnt | src_conn_cur | src_conn_rate | src_get_gpc | src_get_gpc0 | src_get_gpc1 | src_get_gpt | src_glitch_cnt | src_glitch_rate | src_gpc_rate | src_gpc0_rate | src_gpc1_rate | src_http_err_cnt | src_http_err_rate | src_http_fail_cnt | src_http_fail_rate | src_http_req_cnt | src_http_req_rate | src_inc_gpc | src_inc_gpc0 | src_inc_gpc1 | src_is_local | src_kbytes_in | src_kbytes_out | src_port | src_sess_cnt | src_sess_rate | ssl_c_ca_commonname | ssl_c_verify_code | ssl_c_verify | ssl_fc_sni | ssl_fc | ssl_hello_type | ssl_sni_beg | ssl_sni_end | ssl_sni_reg | ssl_sni | ssl_sni_sub | stopping | url_param | var | wait_end | custom_acl; required
      negate: false                          # bool
      case_sensitive: false                  # bool
      hdr_beg:                               # text
      hdr_end:                               # text
      hdr:                                   # text
      hdr_reg:                               # text
      hdr_sub:                               # text
      path_beg:                              # text
      path_end:                              # text
      path:                                  # text
      path_reg:                              # text
      path_dir:                              # text
      path_sub:                              # text
      cust_hdr_beg_name:                     # text
      cust_hdr_beg:                          # text
      cust_hdr_end_name:                     # text
      cust_hdr_end:                          # text
      cust_hdr_name:                         # text
      cust_hdr:                              # text
      cust_hdr_reg_name:                     # text
      cust_hdr_reg:                          # text
      cust_hdr_sub_name:                     # text
      cust_hdr_sub:                          # text
      url_param:                             # text
      url_param_value:                       # text
      var:                                   # text
      var_value:                             # text
      var_comparison: gt                     # gt | ge | eq | lt | le
      ssl_c_verify_code:                     # int 0..500000
      ssl_c_ca_commonname:                   # text
      ssl_hello_type: x1                     # x0 | x1 | x2
      src:                                   # text
      src_bytes_in_rate_comparison: gt       # gt | ge | eq | lt | le
      src_bytes_in_rate:                     # int
      src_bytes_out_rate_comparison: gt      # gt | ge | eq | lt | le
      src_bytes_out_rate:                    # int
      src_conn_cnt_comparison: gt            # gt | ge | eq | lt | le
      src_conn_cnt:                          # int
      src_conn_cur_comparison: gt            # gt | ge | eq | lt | le
      src_conn_cur:                          # int
      src_conn_rate_comparison: gt           # gt | ge | eq | lt | le
      src_conn_rate:                         # int
      src_http_err_cnt_comparison: gt        # gt | ge | eq | lt | le
      src_http_err_cnt:                      # int
      src_http_err_rate_comparison: gt       # gt | ge | eq | lt | le
      src_http_err_rate:                     # int
      src_http_req_cnt_comparison: gt        # gt | ge | eq | lt | le
      src_http_req_cnt:                      # int
      src_http_req_rate_comparison: gt       # gt | ge | eq | lt | le
      src_http_req_rate:                     # int
      src_kbytes_in_comparison: gt           # gt | ge | eq | lt | le
      src_kbytes_in:                         # int
      src_kbytes_out_comparison: gt          # gt | ge | eq | lt | le
      src_kbytes_out:                        # int
      src_port_comparison: gt                # gt | ge | eq | lt | le
      src_port:                              # int
      src_sess_cnt_comparison: gt            # gt | ge | eq | lt | le
      src_sess_cnt:                          # int
      src_sess_rate_comparison: gt           # gt | ge | eq | lt | le
      src_sess_rate:                         # int
      nbsrv:                                 # int 0..500000
      nbsrv_backend:                         # name of a backend
      ssl_fc_sni:                            # text
      ssl_sni:                               # text
      ssl_sni_sub:                           # text
      ssl_sni_beg:                           # text
      ssl_sni_end:                           # text
      ssl_sni_reg:                           # text
      custom_acl:                            # text
      allowed_users:                         # list: name of an user
      allowed_groups:                        # list: name of a group
      http_method:                           # list: CONNECT | DELETE | GET | HEAD | OPTIONS | PATCH | POST | PUT | TRACE
      sc_bytes_in_rate_comparison: gt        # gt | ge | eq | lt | le
      sc_bytes_in_rate:                      # int
      sc_bytes_out_rate_comparison: gt       # gt | ge | eq | lt | le
      sc_bytes_out_rate:                     # int
      sc_clr_gpc_comparison: gt              # gt | ge | eq | lt | le
      sc_clr_gpc:                            # int
      sc_conn_cnt_comparison: gt             # gt | ge | eq | lt | le
      sc_conn_cnt:                           # int
      sc_conn_cur_comparison: gt             # gt | ge | eq | lt | le
      sc_conn_cur:                           # int
      sc_conn_rate_comparison: gt            # gt | ge | eq | lt | le
      sc_conn_rate:                          # int
      sc_get_gpc_comparison: gt              # gt | ge | eq | lt | le
      sc_get_gpc:                            # int
      sc_glitch_cnt_comparison: gt           # gt | ge | eq | lt | le
      sc_glitch_cnt:                         # int
      sc_glitch_rate_comparison: gt          # gt | ge | eq | lt | le
      sc_glitch_rate:                        # int
      sc_gpc_rate_comparison: gt             # gt | ge | eq | lt | le
      sc_gpc_rate:                           # int
      sc_http_err_cnt_comparison: gt         # gt | ge | eq | lt | le
      sc_http_err_cnt:                       # int
      sc_http_err_rate_comparison: gt        # gt | ge | eq | lt | le
      sc_http_err_rate:                      # int
      sc_http_fail_cnt_comparison: gt        # gt | ge | eq | lt | le
      sc_http_fail_cnt:                      # int
      sc_http_fail_rate_comparison: gt       # gt | ge | eq | lt | le
      sc_http_fail_rate:                     # int
      sc_http_req_cnt_comparison: gt         # gt | ge | eq | lt | le
      sc_http_req_cnt:                       # int
      sc_http_req_rate_comparison: gt        # gt | ge | eq | lt | le
      sc_http_req_rate:                      # int
      sc_inc_gpc_comparison: gt              # gt | ge | eq | lt | le
      sc_inc_gpc:                            # int
      sc_sess_cnt_comparison: gt             # gt | ge | eq | lt | le
      sc_sess_cnt:                           # int
      sc_sess_rate_comparison: gt            # gt | ge | eq | lt | le
      sc_sess_rate:                          # int
      src_get_gpc_comparison: gt             # gt | ge | eq | lt | le
      src_get_gpc:                           # int
      src_get_gpt_comparison: gt             # gt | ge | eq | lt | le
      src_get_gpt:                           # int
      src_glitch_cnt_comparison: gt          # gt | ge | eq | lt | le
      src_glitch_cnt:                        # int
      src_glitch_rate_comparison: gt         # gt | ge | eq | lt | le
      src_glitch_rate:                       # int
      src_gpc_rate_comparison: gt            # gt | ge | eq | lt | le
      src_gpc_rate:                          # int
      src_http_fail_cnt_comparison: gt       # gt | ge | eq | lt | le
      src_http_fail_cnt:                     # int
      src_http_fail_rate_comparison: gt      # gt | ge | eq | lt | le
      src_http_fail_rate:                    # int
      src_inc_gpc_comparison: gt             # gt | ge | eq | lt | le
      src_inc_gpc:                           # int
      sc_clr_gpc0_comparison: gt             # gt | ge | eq | lt | le
      sc_clr_gpc0:                           # int
      sc_clr_gpc1_comparison: gt             # gt | ge | eq | lt | le
      sc_clr_gpc1:                           # int
      sc0_clr_gpc0_comparison: gt            # gt | ge | eq | lt | le
      sc0_clr_gpc0:                          # int
      sc0_clr_gpc1_comparison: gt            # gt | ge | eq | lt | le
      sc0_clr_gpc1:                          # int
      sc1_clr_gpc_comparison: gt             # gt | ge | eq | lt | le
      sc1_clr_gpc:                           # int
      sc1_clr_gpc0_comparison: gt            # gt | ge | eq | lt | le
      sc1_clr_gpc0:                          # int
      sc1_clr_gpc1_comparison: gt            # gt | ge | eq | lt | le
      sc1_clr_gpc1:                          # int
      sc2_clr_gpc_comparison: gt             # gt | ge | eq | lt | le
      sc2_clr_gpc:                           # int
      sc2_clr_gpc0_comparison: gt            # gt | ge | eq | lt | le
      sc2_clr_gpc0:                          # int
      sc2_clr_gpc1_comparison: gt            # gt | ge | eq | lt | le
      sc2_clr_gpc1:                          # int
      sc_get_gpc0_comparison: gt             # gt | ge | eq | lt | le
      sc_get_gpc0:                           # int
      sc_get_gpc1_comparison: gt             # gt | ge | eq | lt | le
      sc_get_gpc1:                           # int
      sc0_get_gpc0_comparison: gt            # gt | ge | eq | lt | le
      sc0_get_gpc0:                          # int
      sc0_get_gpc1_comparison: gt            # gt | ge | eq | lt | le
      sc0_get_gpc1:                          # int
      sc1_get_gpc0_comparison: gt            # gt | ge | eq | lt | le
      sc1_get_gpc0:                          # int
      sc1_get_gpc1_comparison: gt            # gt | ge | eq | lt | le
      sc1_get_gpc1:                          # int
      sc2_get_gpc0_comparison: gt            # gt | ge | eq | lt | le
      sc2_get_gpc0:                          # int
      sc2_get_gpc1_comparison: gt            # gt | ge | eq | lt | le
      sc2_get_gpc1:                          # int
      sc_get_gpt_comparison: gt              # gt | ge | eq | lt | le
      sc_get_gpt:                            # int
      sc_get_gpt0_comparison: gt             # gt | ge | eq | lt | le
      sc_get_gpt0:                           # int
      sc0_get_gpt0_comparison: gt            # gt | ge | eq | lt | le
      sc0_get_gpt0:                          # int
      sc1_get_gpt0_comparison: gt            # gt | ge | eq | lt | le
      sc1_get_gpt0:                          # int
      sc2_get_gpt0_comparison: gt            # gt | ge | eq | lt | le
      sc2_get_gpt0:                          # int
      sc_gpc0_rate_comparison: gt            # gt | ge | eq | lt | le
      sc_gpc0_rate:                          # int
      sc_gpc1_rate_comparison: gt            # gt | ge | eq | lt | le
      sc_gpc1_rate:                          # int
      sc0_gpc0_rate_comparison: gt           # gt | ge | eq | lt | le
      sc0_gpc0_rate:                         # int
      sc0_gpc1_rate_comparison: gt           # gt | ge | eq | lt | le
      sc0_gpc1_rate:                         # int
      sc1_gpc0_rate_comparison: gt           # gt | ge | eq | lt | le
      sc1_gpc0_rate:                         # int
      sc1_gpc1_rate_comparison: gt           # gt | ge | eq | lt | le
      sc1_gpc1_rate:                         # int
      sc2_gpc0_rate_comparison: gt           # gt | ge | eq | lt | le
      sc2_gpc0_rate:                         # int
      sc2_gpc1_rate_comparison: gt           # gt | ge | eq | lt | le
      sc2_gpc1_rate:                         # int
      sc_inc_gpc0_comparison: gt             # gt | ge | eq | lt | le
      sc_inc_gpc0:                           # int
      sc_inc_gpc1_comparison: gt             # gt | ge | eq | lt | le
      sc_inc_gpc1:                           # int
      sc0_inc_gpc0_comparison: gt            # gt | ge | eq | lt | le
      sc0_inc_gpc0:                          # int
      sc0_inc_gpc1_comparison: gt            # gt | ge | eq | lt | le
      sc0_inc_gpc1:                          # int
      sc1_inc_gpc0_comparison: gt            # gt | ge | eq | lt | le
      sc1_inc_gpc0:                          # int
      sc1_inc_gpc1_comparison: gt            # gt | ge | eq | lt | le
      sc1_inc_gpc1:                          # int
      sc2_inc_gpc0_comparison: gt            # gt | ge | eq | lt | le
      sc2_inc_gpc0:                          # int
      sc2_inc_gpc1_comparison: gt            # gt | ge | eq | lt | le
      sc2_inc_gpc1:                          # int
      src_clr_gpc0_comparison: gt            # gt | ge | eq | lt | le
      src_clr_gpc0:                          # int
      src_clr_gpc1_comparison: gt            # gt | ge | eq | lt | le
      src_clr_gpc1:                          # int
      src_get_gpc0_comparison: gt            # gt | ge | eq | lt | le
      src_get_gpc0:                          # int
      src_get_gpc1_comparison: gt            # gt | ge | eq | lt | le
      src_get_gpc1:                          # int
      src_gpc0_rate_comparison: gt           # gt | ge | eq | lt | le
      src_gpc0_rate:                         # int
      src_gpc1_rate_comparison: gt           # gt | ge | eq | lt | le
      src_gpc1_rate:                         # int
      src_inc_gpc0_comparison: gt            # gt | ge | eq | lt | le
      src_inc_gpc0:                          # int
      src_inc_gpc1_comparison: gt            # gt | ge | eq | lt | le
      src_inc_gpc1:                          # int
      gpc_number:                            # int 0..100
      gpt_number:                            # int 0..100
      sc_number:                             # int 0..100
      table_name:                            # text
      mapfile:                               # name of a mapfile
      converter:                             # text
      uuid:                                  # UUID
  actions:
    - enabled: true                          # bool
      name:                                  # text; required
      description:                           # text
      test_type: if                          # if | unless
      linked_acls:                           # list: name of an acl
      operator: and                          # and | or
      type:                                  # compression | fcgi_pass_header | fcgi_set_param | http-after-response | http-request | http-response | map_data_use_backend | map_use_backend | monitor_fail | tcp-request | tcp-response | use_backend | use_server | custom; required
      use_backend:                           # name of a backend
      use_server:                            # name of a server
      fcgi_pass_header:                      # text
      fcgi_set_param:                        # text
      monitor_fail_uri:                      # text
      custom:                                # text
      http_after_response_action:            # add-header | allow | capture | del-header | del-map | do-log | replace-header | replace-value | sc-add-gpc | sc-inc-gpc | sc-inc-gpc0 | sc-inc-gpc1 | sc-set-gpt | sc-set-gpt0 | set-header | set-log-level | set-map | set-status | set-var | set-var-fmt | strict-mode | unset-var
      http_after_response_option:            # text
      http_request_action:                   # add-acl | add-header | allow | auth | cache-use | capture | del-acl | del-header | del-map | deny | disable-l7-retry | do-log | do-resolve | early-hint | lua | normalize-uri | redirect | reject | replace-header | replace-path | replace-pathq | replace-uri | replace-value | return | sc-add-gpc | sc-inc-gpc | sc-inc-gpc0 | sc-inc-gpc1 | sc-set-gpt | sc-set-gpt0 | send-spoe-group | set-dst | set-dst-port | set-fc-mark | set-fc-tos | set-header | set-log-level | set-map | set-method | set-nice | set-path | set-pathq | set-priority-class | set-priority-offset | set-query | set-src | set-src-port | set-timeout | set-uri | set-var | set-var-fmt | silent-drop | strict-mode | tarpit | track-sc0 | track-sc1 | track-sc2 | unset-var | use-service | wait-for-body | wait-for-handshake
      http_request_option:                   # text
      http_response_action:                  # add-acl | add-header | allow | cache-store | capture | del-acl | del-header | del-map | deny | do-log | lua | redirect | replace-header | replace-value | return | sc-add-gpc | sc-inc-gpc | sc-inc-gpc0 | sc-inc-gpc1 | sc-set-gpt | sc-set-gpt0 | send-spoe-group | set-fc-mark | set-fc-tos | set-header | set-log-level | set-map | set-nice | set-status | set-timeout | set-var | set-var-fmt | silent-drop | strict-mode | track-sc0 | track-sc1 | track-sc2 | unset-var | wait-for-body
      http_response_option:                  # text
      tcp_request_action:                    # connection_accept | connection_expect-netscaler-cip | connection_expect-proxy | connection_fc-silent-drop | connection_reject | connection_sc-add-gpc | connection_sc-inc-gpc | connection_sc-inc-gpc0 | connection_sc-inc-gpc1 | connection_sc-set-gpt | connection_sc-set-gpt0 | connection_send-spoe-group | connection_set-dst | connection_set-dst-port | connection_set-fc-mark | connection_set-fc-tos | connection_set-log-level | connection_set-src | connection_set-src-port | connection_set-var | connection_set-var-fmt | connection_silent-drop | connection_track-sc0 | connection_track-sc1 | connection_track-sc2 | connection_unset-var | content_accept | content_capture | content_do-resolve | content_lua | content_reject | content_sc-add-gpc | content_sc-inc-gpc | content_sc-inc-gpc0 | content_sc-inc-gpc1 | content_sc-set-gpt | content_sc-set-gpt0 | content_send-spoe-group | content_set-dst | content_set-dst-port | content_set-fc-mark | content_set-fc-tos | content_set-log-level | content_set-nice | content_set-priority-class | content_set-priority-offset | content_set-src | content_set-src-port | content_set-var | content_set-var-fmt | content_silent-drop | content_switch-mode | content_track-sc0 | content_track-sc1 | content_track-sc2 | content_unset-var | content_use-service | inspect-delay | session_accept | session_attach-srv | session_reject | session_sc-add-gpc | session_sc-inc-gpc | session_sc-inc-gpc0 | session_sc-inc-gpc1 | session_sc-set-gpt | session_sc-set-gpt0 | session_send-spoe-group | session_set-dst | session_set-dst-port | session_set-fc-mark | session_set-fc-tos | session_set-log-level | session_set-src | session_set-src-port | session_set-var | session_set-var-fmt | session_silent-drop | session_track-sc0 | session_track-sc1 | session_track-sc2 | session_unset-var
      tcp_request_option:                    # text
      tcp_response_action:                   # content_accept | content_close | content_lua | content_reject | content_sc-add-gpc | content_sc-inc-gpc | content_sc-inc-gpc0 | content_sc-inc-gpc1 | content_sc-set-gpt | content_sc-set-gpt0 | content_send-spoe-group | content_set-fc-mark | content_set-fc-tos | content_set-log-level | content_set-nice | content_set-var | content_set-var-fmt | content_silent-drop | content_unset-var | inspect-delay
      tcp_response_option:                   # text
      map_data_use_backend_file:             # name of a mapfile
      map_data_use_backend_default:          # name of a backend
      map_data_use_backend_input:            # text
      map_use_backend_file:                  # name of a mapfile
      map_use_backend_default:               # name of a backend
      compression_algo_res: gzip             # gzip | deflate | raw-deflate
      compression_algo_req: gzip             # gzip | deflate | raw-deflate
      compression_mime_res:                  # list: text
      compression_mime_req:                  # list: text
      compression_offloading: false          # bool
      compression_minsize_res: 1500          # int 0..1000000
      compression_minsize_req: 1500          # int 0..1000000
      compression_direction: response        # response | request | both
      gpc_number:                            # int 0..100
      gpt_number:                            # int 0..100
      sc_number:                             # int 0..100
      mapfile:                               # name of a mapfile
      map_default:                           # text
      sample_fetch:                          # text
      uuid:                                  # UUID
  luas:
    - enabled: true                          # bool
      name:                                  # text; required
      description:                           # text
      preload: true                          # bool
      filename_scheme: id                    # id | name
      content:                               # text; required
      uuid:                                  # UUID
  fcgis:
    - enabled: true                          # bool
      name:                                  # text; required
      description:                           # text
      docroot:                               # text; required
      index:                                 # text
      path_info:                             # text
      log_stderr: false                      # bool
      keep_conn: true                        # bool
      get_values: false                      # bool
      mpxs_conns: false                      # bool
      max_reqs:                              # int 1..100000
      linked_actions:                        # list: name of an action
      uuid:                                  # UUID
  errorfiles:
    - name:                                  # text; required
      description:                           # text
      code: x503                             # x200 | x400 | x403 | x405 | x408 | x429 | x500 | x502 | x503 | x504
      content:                               # text; required
      uuid:                                  # UUID
  mapfiles:
    - name:                                  # text; required
      description:                           # text
      type: dom                              # beg | dom | end | int | ip | reg | str | sub
      content:                               # text
      url:                                   # URL
      uuid:                                  # UUID
  groups:
    - enabled: true                          # bool
      name:                                  # text; required
      description:                           # text
      members:                               # list: name of an user
      add_userlist: false                    # bool
      uuid:                                  # UUID
  users:
    - enabled: true                          # bool
      name:                                  # text; required
      description:                           # text
      password:                              # text; required
      uuid:                                  # UUID
  cpus:
    - enabled: true                          # bool
      name:                                  # text; required
      thread_id:                             # all | odd | even | x1 | x2 | x3 | x4 | x5 | x6 | x7 | x8 | x9 | x10 | x11 | x12 | x13 | x14 | x15 | x16 | x17 | x18 | x19 | x20 | x21 | x22 | x23 | x24 | x25 | x26 | x27 | x28 | x29 | x30 | x31 | x32 | x33 | x34 | x35 | x36 | x37 | x38 | x39 | x40 | x41 | x42 | x43 | x44 | x45 | x46 | x47 | x48 | x49 | x50 | x51 | x52 | x53 | x54 | x55 | x56 | x57 | x58 | x59 | x60 | x61 | x62 | x63; required
      cpu_id:                                # list: all | odd | even | x0 | x1 | x2 | x3 | x4 | x5 | x6 | x7 | x8 | x9 | x10 | x11 | x12 | x13 | x14 | x15 | x16 | x17 | x18 | x19 | x20 | x21 | x22 | x23 | x24 | x25 | x26 | x27 | x28 | x29 | x30 | x31 | x32 | x33 | x34 | x35 | x36 | x37 | x38 | x39 | x40 | x41 | x42 | x43 | x44 | x45 | x46 | x47 | x48 | x49 | x50 | x51 | x52 | x53 | x54 | x55 | x56 | x57 | x58 | x59 | x60 | x61 | x62 | x63; required
      uuid:                                  # UUID
  resolvers:
    - enabled: true                          # bool
      name:                                  # text; required
      description:                           # text
      nameservers:                           # list: text
      parse_resolv_conf: false               # bool
      resolve_retries: 3                     # int 0..100000
      timeout_resolve: 1s                    # text
      timeout_retry: 1s                      # text
      accepted_payload_size:                 # int 0..65535
      hold_valid:                            # text
      hold_obsolete:                         # text
      hold_refused:                          # text
      hold_nx:                               # text
      hold_timeout:                          # text
      hold_other:                            # text
      uuid:                                  # UUID
  mailers:
    - enabled: true                          # bool
      name:                                  # text; required
      description:                           # text
      mailservers:                           # list: text; required
      sender:                                # email address; required
      recipient:                             # email address; required
      loglevel: alert                        # emerg | alert | crit | err | warning | notice | info | debug
      timeout: 30                            # text 4..10000
      hostname:                              # host name
      uuid:                                  # UUID
  cronjobs:
    sync_certs: false                        # bool
    reload_service: false                    # bool
    restart_service: false                   # bool
```

## caddy

Plugin: os-caddy

```yaml
caddy:
  enabled: false                             # bool
  enable_layer4: false                       # bool
  strict_sni_host: false                     # bool
  http_port:                                 # port
  https_port:                                # port
  tls_email:                                 # email address
  tls_auto_https:                            # off | disable_redirects | disable_certs | ignore_loaded_certs
  tls_dns_provider:                          # cloudflare
  tls_dns_api_key:                           # text
  tls_dns_propagation_timeout: false         # bool
  tls_dns_propagation_timeout_period:        # int 1..
  tls_dns_propagation_delay:                 # int 1..
  tls_dns_propagation_resolvers:             # address
  tls_dns_ech_domain:                        # host name
  accesslist:                                # name of an accesslist
  client_ip_headers:                         # list: name of a header
  proxy_protocol_allow:                      # list: network
  disable_superuser: 0                       # 0 | 1
  grace_period: 10                           # int 1..20
  http_versions: [h1, h2]                    # list: h1 | h2 | h3
  timeout_read_body:                         # int 0..
  timeout_read_header:                       # int 0..
  timeout_write:                             # int 0..
  timeout_idle:                              # int 0..
  log_credentials: false                     # bool
  log_access_plain: false                    # bool
  log_access_plain_keep: 10                  # int 1..
  log_level:                                 # DEBUG | WARN | ERROR | PANIC | FATAL
  dyn_dns_simple_http:                       # URL
  dyn_dns_interface:                         # interface
  dyn_dns_interval:                          # int 1..2147483647
  dyn_dns_ip_versions:                       # ipv4 | ipv6
  dyn_dns_ttl:                               # int 0..2147483647
  dyn_dns_update_only: false                 # bool
  auth_provider:                             # authelia | authentik
  auth_to_domain:                            # host name
  auth_to_port:                              # port
  auth_to_tls: 0                             # 0 | 1
  auth_to_uri:                               # text
  copy_headers:                              # list: name of a header
  reverseproxy:
    reverse:
      - enabled: true                        # bool
        from_domain:                         # host name; required
        from_port:                           # port
        accesslist:                          # name of an accesslist
        basicauth:                           # list: name of a basicauth
        description:                         # text
        header:                              # list: name of a header
        dns_challenge: false                 # bool
        dns_challenge_override_domain:       # host name
        custom_certificate:                  # certificate
        access_log: false                    # bool
        dyn_dns: false                       # bool
        acme_passthrough:                    # host name
        disable_tls: 0                       # 0 | 1
        client_auth_mode:                    # request | require | verify_if_given
        client_auth_trust_pool:              # list: certificate
        uuid:                                # UUID
    subdomain:
      - enabled: true                        # bool
        reverse:                             # name of a reverse; required
        from_domain:                         # host name; required
        accesslist:                          # name of an accesslist
        basicauth:                           # list: name of a basicauth
        header:                              # list: name of a header
        description:                         # text
        dyn_dns: false                       # bool
        acme_passthrough:                    # host name
        client_auth_mode:                    # request | require | verify_if_given
        client_auth_trust_pool:              # list: certificate
        uuid:                                # UUID
    handle:
      - enabled: true                        # bool
        reverse:                             # name of a reverse; required
        subdomain:                           # name of a subdomain
        handle_type: handle                  # handle | handle_path
        handle_path:                         # text
        accesslist:                          # name of an accesslist
        basicauth:                           # list: name of a basicauth
        header:                              # list: name of a header
        handle_directive: reverse_proxy      # reverse_proxy | redir
        to_domain:                           # list: host name; required
        to_port:                             # port
        to_path:                             # text
        forward_auth: false                  # bool
        http_tls: 0                          # 0 | 1 | 2
        http_version:                        # http1 | http2 | http3
        http_keepalive:                      # int 0..86400
        http_tls_insecure_skip_verify: false # bool
        http_tls_trusted_ca_certs:           # certificate
        http_tls_server_name:                # host name
        lb_policy:                           # first | round_robin | least_conn | ip_hash | client_ip_hash | uri_hash
        lb_retries:                          # int 1..
        lb_try_duration:                     # int 1..
        lb_try_interval:                     # int
        passive_health_fail_duration:        # int 1..
        passive_health_max_fails:            # int 2..
        passive_health_unhealthy_status:     # text
        passive_health_unhealthy_latency:    # int 1..
        passive_health_unhealthy_request_count:  # int 1..
        description:                         # text
        health_uri:                          # text
        health_upstream:                     # address:port
        health_port:                         # int 1..65535
        health_interval:                     # int 1..
        health_passes:                       # int 1..
        health_fails:                        # int 1..
        health_timeout:                      # int 1..
        health_status:                       # text
        health_body:                         # text
        health_follow_redirects: false       # bool
        uuid:                                # UUID
    accesslist:
      - accesslist_name:                     # text; required
        client_ips:                          # list: address or network; required
        accesslist_invert: false             # bool
        http_response_code:                  # int 100..599
        http_response_message:               # text
        request_matcher: client_ip           # client_ip | remote_ip
        description:                         # text
        uuid:                                # UUID
    basicauth:
      - basicauthuser:                       # text; required
        hash_algorithm: bcrypt               # argon2id | bcrypt
        basicauthpass:                       # password or its hash; required
        description:                         # text
        uuid:                                # UUID
    header:
      - header_up_down: header_up            # header_up | header_down | header
        header_type:                         # text; required
        header_value:                        # text
        header_replace:                      # text
        header_defer: false                  # bool
        description:                         # text
        uuid:                                # UUID
    layer4:
      - enabled: true                        # bool
        sequence:                            # int 1..99999; automatic
        type: listener_wrappers              # listener_wrappers | packet_conn_wrappers | global
        protocol: tcp                        # tcp | udp
        from_port:                           # port
        from_domain:                         # list: host name
        from_openvpn_modes:                  # auth_sha256_normal | auth_sha256_inverse | auth_sha512_normal | auth_sha512_inverse | crypt | crypt2_client | crypt2_server
        from_openvpn_static_key:             # list: name of a layer4openvpn
        matchers: tlssni                     # any | dns | http | httphost | openvpn | postgres | proxy_protocol | quic | quicsni | rdp | socks4 | socks5 | ssh | tls | tlssni | winbox | wireguard | xmpp
        invert_matchers: false               # bool
        to_domain:                           # list: host name; required
        terminate_tls: false                 # bool
        to_port:                             # port; required
        originate_tls:                       # tls | tls_insecure_skip_verify
        proxy_protocol:                      # v1 | v2
        lb_policy:                           # first | ip_hash | least_conn | random_choose | round_robin
        lb_try_duration:                     # int 1..
        lb_try_interval:                     # int 1..
        active_health_port:                  # int 1..65535
        active_health_interval:              # int 1..
        active_health_timeout:               # int 1..
        passive_health_fail_duration:        # int 1..
        passive_health_max_fails:            # int 1..
        passive_health_unhealthy_connection_count:  # int 1..
        remote_ip:                           # list: address or network
        description:                         # text
        uuid:                                # UUID
    layer4openvpn:
      - static_key:                          # text; required
        description:                         # text; required
        uuid:                                # UUID
```

## nginx

Plugin: os-nginx

```yaml
nginx:
  enabled: false                             # bool
  ban_ttl: 4320                              # int 0..
  webgui:
    limitnetworks: false                     # bool
  http:
    workerprocesses: 1                       # int 1..
    workerconnections: 1024                  # int 1..
    sendfile: false                          # bool
    keepalive_timeout:                       # int
    reset_timedout: false                    # bool
    default_type:                            # text
    server_names_hash_bucket_size:           # int 1..
    server_names_hash_max_size:              # int 1..
    variables_hash_max_size:                 # int 1..
    variables_hash_bucket_size:              # int 1..
    ban_response: 403                        # 403 | 444
    log_perm_ban: false                      # bool
    bots_ua: [Python-urllib, Nmap, python-requests, libwww-perl, MJ12bot, Jorgee, fasthttp, libwww, Telesphoreo, A6-Indexer, ltx71, okhttp, ZmEu, sqlmap, LMAO/2.0, l9explore, l9tcpid, Masscan, zgrab, Ronin/2.0, Hakai/2.0, Indy\sLibrary, "^Mozilla/[\d\.]+$", Morfeus\sFucking\sScanner, "MSIE\s[0-6]\.\d+"] # list: text
    headers_more_enable: false               # bool
  userlist:
    - name:                                  # text; required
      users:                                 # list: name of a credential; required
      uuid:                                  # UUID
  credential:
    - username:                              # text; required
      password:                              # text; required
      uuid:                                  # UUID
  upstream:
    - description:                           # text; required
      serverentries:                         # list: name of an upstream_server; required
      load_balancing_algorithm:              # ip_hash
      keepalive:                             # int 0..
      keepalive_requests:                    # int 1..
      keepalive_timeout:                     # int 1..
      host_port:                             # int 1..
      x_forwarded_host_verbatim: false       # bool
      proxy_protocol: false                  # bool
      store: false                           # bool
      tls_enable: false                      # bool
      tls_client_certificate:                # certificate
      tls_name_override:                     # host name
      tls_protocol_versions:                 # list: TLSv1 | TLSv1.1 | TLSv1.2 | TLSv1.3
      tls_session_reuse: true                # bool
      tls_trusted_certificate:               # list: certificate
      tls_verify: true                       # bool
      tls_verify_depth:                      # int 1..
      uuid:                                  # UUID
  upstream_server:
    - description:                           # text; required
      server:                                # host name; required
      port:                                  # port; required
      priority:                              # int 0..; required
      max_conns:                             # int
      max_fails:                             # int
      fail_timeout:                          # int
      no_use:                                # down | backup
      uuid:                                  # UUID
  location:
    - description:                           # text; required
      urlpattern:                            # text; required
      matchtype:                             # = | ~ | ~* | ^~
      enable_secrules: false                 # bool
      enable_learning_mode: false            # bool
      secrules_errorpage:                    # name of an errorpage
      xss_block_score:                       # int
      sqli_block_score:                      # int
      custom_policy:                         # list: name of a custom_policy
      upstream:                              # name of an upstream
      path_prefix:                           # text
      cache_path:                            # name of a cache_path
      cache_use_stale:                       # list: error | timeout | invalid_header | updating | http_403 | http_404 | http_429 | http_500 | http_502 | http_503 | http_504
      cache_methods:                         # list: POST
      cache_min_uses: 1                      # int
      cache_valid:                           # int
      proxy_cache_valid:                     # list: name of a proxy_cache_valid
      cache_background_update: false         # bool
      cache_lock: false                      # bool
      cache_revalidate: false                # bool
      root:                                  # text
      rewrites:                              # list: name of a http_rewrite
      index:                                 # list: text
      autoindex: false                       # bool
      authbasic:                             # text
      authbasicuserfile:                     # name of an userlist
      advanced_acl: false                    # bool
      force_https:                           # text
      php_enable: false                      # bool
      php_override_scriptname:               # text
      limit_request_connections:             # list: name of a limit_request_connection
      max_body_size:                         # text
      body_buffer_size:                      # text
      honeypot: false                        # bool
      websocket: false                       # bool
      upstream_keepalive: false              # bool
      proxy_buffer_size:                     # int 1..
      proxy_buffers_count:                   # int 1..
      proxy_buffers_size:                    # int 1..
      proxy_busy_buffers_size:               # int 1..
      proxy_ignore_client_abort: false       # bool
      proxy_request_buffering: true          # bool
      proxy_buffering: true                  # bool
      proxy_read_timeout:                    # int 1..
      proxy_send_timeout:                    # int 1..
      ip_acl:                                # name of an ip_acl
      satisfy:                               # any | all
      proxy_max_temp_file_size:              # int 0..
      proxy_ssl_server_name: false           # bool
      errorpages:                            # list: name of an errorpage
      proxy_intercept_errors: Inherit        # Inherit | on | off
      uuid:                                  # UUID
  custom_policy:
    - name:                                  # text; required
      naxsi_rules:                           # list: name of a naxsi_rule; required
      value:                                 # int; required
      operator: ">="                         # >= | > | < | <=
      action: BLOCK                          # BLOCK | ALLOW | DROP | LOG
      uuid:                                  # UUID
  naxsi_rule:
    - description:                           # text; required
      ruletype:                              # main | basic; required
      message:                               # text
      identifier:                            # list: text; required
      dollar_url:                            # text
      match_value:                           # text
      match_type: id                         # id | wl
      negate: false                          # bool
      score:                                 # int
      regex: false                           # bool
      args: false                            # bool
      url: false                             # bool
      headers: false                         # bool
      body: false                            # bool
      dollar_args_var:                       # text
      dollar_body_var:                       # text
      dollar_headers_var:                    # text
      file_extension: false                  # bool
      raw_body: false                        # bool
      name: false                            # bool
      uuid:                                  # UUID
  http_server:
    - servername:                            # list: text; required
      syslog_targets:                        # list: name of a syslog_target
      listen_http_address:                   # list: text
      listen_https_address:                  # list: text
      default_server: false                  # bool
      tls_reject_handshake: false            # bool
      proxy_protocol: false                  # bool
      trusted_proxies:                       # list: text
      trusted_proxies_alias:                 # name of an alias
      real_ip_source:                        # X-Real-IP | X-Forwarded-For | proxy_protocol | CF-Connecting-IP
      locations:                             # list: name of a location
      rewrites:                              # list: name of a http_rewrite
      root:                                  # text
      certificate:                           # certificate
      ca:                                    # list: certificate
      verify_client: off                     # off | on | optional | optional_no_ca
      access_log_format: main                # main | main_ext | anonymized | disabled
      error_log_level: error                 # emerg | alert | crit | error | warn | notice | info
      log_handshakes: true                   # bool
      enable_acme_support: true              # bool
      charset:                               # utf-8
      https_only: false                      # bool
      http2: true                            # bool
      enable_http3: false                    # bool
      tls_protocols: [TLSv1.2, TLSv1.3]      # list: TLSv1.2 | TLSv1.3
      tls_ciphers:                           # text
      tls_ecdh_curve:                        # text
      tls_prefer_server_ciphers: true        # bool
      resolver:                              # name of a resolver
      ocsp_stapling: false                   # bool
      ocsp_verify: false                     # bool
      block_nonpublic_data: false            # bool
      disable_bot_protection: false          # bool
      disable_gzip: false                    # bool
      naxsi_whitelist_srcip:                 # list: text
      naxsi_extensive_log: false             # bool
      sendfile: true                         # bool
      client_header_buffer_size: 1           # int 1..
      large_client_header_buffers_number: 4  # int 1..
      large_client_header_buffers_size: 8    # int 1..
      security_header:                       # name of a security_header
      limit_request_connections:             # list: name of a limit_request_connection
      max_body_size:                         # text
      body_buffer_size:                      # text
      ip_acl:                                # name of an ip_acl
      advanced_acl_server:                   # authentication server
      satisfy:                               # any | all
      zero_rtt: false                        # bool
      errorpages:                            # list: name of an errorpage
      proxy_intercept_errors: false          # bool
      uuid:                                  # UUID
  stream_server:
    - listen_address:                        # list: text
      syslog_targets:                        # list: name of a syslog_target
      udp: false                             # bool
      trusted_proxies:                       # list: text
      proxy_protocol: false                  # bool
      certificate:                           # certificate
      ca:                                    # certificate
      verify_client: off                     # off | on | optional | optional_no_ca
      access_log_format: main                # main | main_ext | anonymized | disabled
      error_log_level: info                  # emerg | alert | crit | error | warn | notice | info
      route_field: upstream                  # upstream | sni_upstream_map
      upstream:                              # name of an upstream
      sni_upstream_map:                      # name of a sni_hostname_upstream_map
      ip_acl:                                # name of an ip_acl
      proxy_responses:                       # int 0..
      proxy_connect_timeout:                 # int 0..
      proxy_timeout:                         # int 0..
      uuid:                                  # UUID
  sni_hostname_upstream_map:
    - description:                           # text; required
      uuid:                                  # UUID
      entries:
        - hostname:                          # host name; required
          upstream:                          # name of an upstream; required
  ip_acl:
    - description:                           # text; required
      default_action:                        # deny | allow
      uuid:                                  # UUID
      entries:
        - network:                           # address or network; required
          action: deny                       # deny | allow
  resolver:
    - description:                           # text; required
      address:                               # list: text; required
      valid:                                 # int 1..
      ipv4_off: false                        # bool
      ipv6_off: false                        # bool
      timeout:                               # int 1..
      uuid:                                  # UUID
  http_rewrite:
    - description:                           # text; required
      source:                                # text; required
      destination:                           # text; required
      flag:                                  # break | last | redirect | permanent
      uuid:                                  # UUID
  security_header:
    - description:                           # text; required
      referrer:                              # no-referrer | no-referrer-when-downgrade | same-origin | origin | strict-origin | strict-origin-when-cross-origin | origin-when-cross-origin | unsafe-url
      xssprotection:                         # 1; mode=block | 0 | 1
      content_type_options: false            # bool
      strict_transport_security_time:        # int
      strict_transport_security_include_subdomains: true # bool
      strict_transport_security_preload: false # bool
      enable_csp: false                      # bool
      csp_log_violations: false              # bool
      csp_report_only: false                 # bool
      csp_default_src_enabled: false         # bool
      csp_default_src_data_urls: false       # bool
      csp_default_src_http_urls:             # list: text
      csp_default_src_inline: false          # bool
      csp_default_src_eval: false            # bool
      csp_default_src_self: false            # bool
      csp_default_src_blob: false            # bool
      csp_default_src_mediastream: false     # bool
      csp_default_src_filesystem: false      # bool
      csp_default_src_none: false            # bool
      csp_script_src_enabled: false          # bool
      csp_script_src_data_urls: false        # bool
      csp_script_src_http_urls:              # list: text
      csp_script_src_inline: false           # bool
      csp_script_src_eval: false             # bool
      csp_script_src_self: false             # bool
      csp_script_src_blob: false             # bool
      csp_script_src_mediastream: false      # bool
      csp_script_src_filesystem: false       # bool
      csp_script_src_none: false             # bool
      csp_img_src_enabled: false             # bool
      csp_img_src_data_urls: false           # bool
      csp_img_src_http_urls:                 # list: text
      csp_img_src_inline: false              # bool
      csp_img_src_eval: false                # bool
      csp_img_src_self: false                # bool
      csp_img_src_blob: false                # bool
      csp_img_src_mediastream: false         # bool
      csp_img_src_filesystem: false          # bool
      csp_img_src_none: false                # bool
      csp_style_src_enabled: false           # bool
      csp_style_src_data_urls: false         # bool
      csp_style_src_http_urls:               # list: text
      csp_style_src_inline: false            # bool
      csp_style_src_eval: false              # bool
      csp_style_src_self: false              # bool
      csp_style_src_blob: false              # bool
      csp_style_src_mediastream: false       # bool
      csp_style_src_filesystem: false        # bool
      csp_style_src_none: false              # bool
      csp_media_src_enabled: false           # bool
      csp_media_src_data_urls: false         # bool
      csp_media_src_http_urls:               # list: text
      csp_media_src_inline: false            # bool
      csp_media_src_eval: false              # bool
      csp_media_src_self: false              # bool
      csp_media_src_blob: false              # bool
      csp_media_src_mediastream: false       # bool
      csp_media_src_filesystem: false        # bool
      csp_media_src_none: false              # bool
      csp_font_src_enabled: false            # bool
      csp_font_src_data_urls: false          # bool
      csp_font_src_http_urls:                # list: text
      csp_font_src_inline: false             # bool
      csp_font_src_eval: false               # bool
      csp_font_src_self: false               # bool
      csp_font_src_blob: false               # bool
      csp_font_src_mediastream: false        # bool
      csp_font_src_filesystem: false         # bool
      csp_font_src_none: false               # bool
      csp_frame_src_enabled: false           # bool
      csp_frame_src_data_urls: false         # bool
      csp_frame_src_http_urls:               # list: text
      csp_frame_src_inline: false            # bool
      csp_frame_src_eval: false              # bool
      csp_frame_src_self: false              # bool
      csp_frame_src_blob: false              # bool
      csp_frame_src_mediastream: false       # bool
      csp_frame_src_filesystem: false        # bool
      csp_frame_src_none: false              # bool
      csp_frame_ancestors_enabled: false     # bool
      csp_frame_ancestors_data_urls: false   # bool
      csp_frame_ancestors_http_urls:         # list: text
      csp_frame_ancestors_self: false        # bool
      csp_frame_ancestors_blob: false        # bool
      csp_frame_ancestors_mediastream: false # bool
      csp_frame_ancestors_filesystem: false  # bool
      csp_frame_ancestors_none: false        # bool
      csp_connect_src_enabled: false         # bool
      csp_connect_src_http_urls:             # list: text
      csp_connect_src_none: false            # bool
      csp_worker_src_enabled: false          # bool
      csp_worker_src_data_urls: false        # bool
      csp_worker_src_http_urls:              # list: text
      csp_worker_src_inline: false           # bool
      csp_worker_src_eval: false             # bool
      csp_worker_src_self: false             # bool
      csp_worker_src_blob: false             # bool
      csp_worker_src_filesystem: false       # bool
      csp_worker_src_none: false             # bool
      csp_form_action_enabled: false         # bool
      csp_form_action_data_urls: false       # bool
      csp_form_action_http_urls:             # list: text
      csp_form_action_inline: false          # bool
      csp_form_action_eval: false            # bool
      csp_form_action_self: false            # bool
      csp_form_action_blob: false            # bool
      csp_form_action_mediastream: false     # bool
      csp_form_action_filesystem: false      # bool
      csp_form_action_none: false            # bool
      uuid:                                  # UUID
  limit_zone:
    - description:                           # text; required
      key: binary_remote_addr                # binary_remote_addr
      rate_unit: r/s                         # r/s | r/m
      size: 10                               # int 1..
      rate: 20                               # int 1..
      uuid:                                  # UUID
  errorpage:
    - name:                                  # text; required
      statuscodes:                           # list: 400 | 401 | 403 | 404 | 405 | 407 | 408 | 410 | 415 | 429 | 431 | 500 | 501 | 502 | 503 | 504; required
      pagecontent:                           # Base64
      redirect:                              # URL
      response:                              # 200 | 300 | 301 | 302 | 401 | 403 | 404 | 451 | 500 | 503
      uuid:                                  # UUID
  tls_fingerprint:
    - description:                           # text; required
      user_agent:                            # text; required
      trusted: false                         # bool
      curves:                                # text
      ciphers:                               # text; required
      uuid:                                  # UUID
  limit_request_connection:
    - limit_zone:                            # list: name of a limit_zone; required
      connection_count: 5                    # int 1..
      burst:                                 # int 1..
      nodelay: true                          # bool
      description:                           # text; required
      uuid:                                  # UUID
  cache_path:
    - path:                                  # text; required
      size:                                  # int 10..
      inactive:                              # int 1..
      use_temp_path: false                   # bool
      max_size:                              # int 1..
      uuid:                                  # UUID
  proxy_cache_valid:
    - description:                           # text; required
      code: [any]                            # list: text
      valid:                                 # int 1..; required
      uuid:                                  # UUID
  syslog_target:
    - description:                           # text; required
      host:                                  # host name; required
      port:                                  # port
      facility: local7                       # kern | user | mail | daemon | auth | intern | lpr | news | uucp | clock | authpriv | ftp | ntp | audit | alert | cron | local0 | local1 | local2 | local3 | local4 | local5 | local6 | local7
      severity: error                        # debug | info | notice | warn | error | crit | alert | emerg
      tag:                                   # text
      nohostname: false                      # bool
      uuid:                                  # UUID
```

## squid

Plugin: os-squid

```yaml
squid:
  enabled: false                             # bool
  error_pages:                               # opnsense | custom
  icp_port:                                  # int 1..65535
  alternate_dns_servers:                     # list: text
  forwarded_for_handling:                    # on | off | transparent | delete | truncate
  uri_whitespace_handling:                   # strip | deny | allow | encode | chop
  enable_pinger: true                        # bool
  use_via_header: false                      # bool
  suppress_version: false                    # bool
  connecttimeout:                            # int 1..120
  visible_email:                             # email address
  visible_hostname:                          # text
  error_pages_template:                      # text
  logging:
    ignore_log_acl:                          # list: text
    target:                                  # file_extendend | file_json | syslog | syslog_json
    enabled:
      access_log: true                       # bool
      store_log: true                        # bool
  cache:
    local:
      enabled: false                         # bool
      directory: /var/squid/cache            # text
      cache_mem: 256                         # int 0..
      maximum_object_size:                   # int 1..99999
      maximum_object_size_in_memory:         # int 1..99999
      memory_cache_mode:                     # always | disk | network
      size: 100                              # int 1..
      swap_timeout:                          # int 0..
      max_swap_rate:                         # int 0..
      slot_size:                             # int 4096..
      cache_linux_packages: false            # bool
      cache_windows_updates: false           # bool
  traffic:
    enabled: false                           # bool
    max_download_size:                       # int 1..
    max_upload_size:                         # int 1..
    overall_bandwidth_trotteling:            # int 1..
    per_host_trotteling:                     # int 1..
  parentproxy:
    enabled: false                           # bool
    host:                                    # host name
    enableauth: false                        # bool
    user: username                           # text
    password: password                       # text
    port:                                    # port
    localdomains:                            # list: text
    localips:                                # list: text
  forward:
    interfaces:                              # list: interface
    port: 3128                               # int 1..65535
    sslbumpport: 3129                        # int 1..65535
    sslbump: false                           # bool
    sslurlonly: false                        # bool
    sslcertificate:                          # certificate
    sslnobumpsites:                          # list: text
    workers:                                 # int 1..100
    ssl_crtd_storage_max_size: 4             # int 1..65535
    sslcrtd_children: 5                      # int 1..32
    snmp_enable: false                       # bool
    snmp_port: 3401                          # int 1..65535
    snmp_password: public                    # text
    ftp_interfaces:                          # list: interface
    ftp_port: 2121                           # int 1..65535
    ftp_transparent_mode: false              # bool
    add_acl_for_interface_subnets: true      # bool
    transparent_mode: false                  # bool
    acl:
      allowed_subnets:                       # list: text
      unrestricted:                          # list: text
      banned_hosts:                          # list: text
      allow_whitelist_banned_hosts: true     # bool
      white_list:                            # list: text
      black_list:                            # list: text
      browser:                               # list: text
      mime_type:                             # list: text
      googleapps:                            # host name
      youtube:                               # strict | moderate
      safe_ports: ["80:http", "21:ftp", "443:https", "70:gopher", "210:wais", "1025-65535:unregistered ports", "280:http-mgmt", "488:gss-http", "591:filemaker", "777:multiling http"] # list: text
      ssl_ports: ["443:https"]               # list: text
      remote_acls:
        - enabled: true                      # bool
          filename:                          # text; required
          url:                               # URL; required
          username:                          # text
          password:                          # text
          filter:                            # list: text
          ssl_no_verify: false               # bool
          description:                       # text; required
          uuid:                              # UUID
    icap:
      enabled: false                         # bool
      request_url:                           # text
      response_url:                          # text
      send_client_ip: true                   # bool
      send_username: false                   # bool
      encode_username: false                 # bool
      username_header: X-Username            # text
      enable_preview: true                   # bool
      preview_size: 1024                     # int
      options_ttl: 60                        # int
      exclude:                               # list: text
    authentication:
      method:                                # list: authentication server
      auth_enforce_group:                    # list: group
      realm:                                 # text
      credentialsttl:                        # int 1..
      children:                              # int 1..
  pac:
    proxy:
      - name:                                # text; required
        proxy_type:                          # PROXY | DIRECT | HTTP | HTTPS | SOCKS | SOCKS4 | SOCKS5; required
        url:                                 # text
        description:                         # text
        uuid:                                # UUID
    match:
      - name:                                # text; required
        description:                         # text
        negate: false                        # bool
        match_type:                          # url_matches | hostname_matches | dns_domain_is | destination_in_net | my_ip_in_net | plain_hostname | is_resolvable | dns_domain_levels | weekday_range | date_range | time_range; required
        hostname:                            # text
        url:                                 # text
        network:                             # address or network
        domain_level_from:                   # int 0..
        domain_level_to:                     # int 0..
        time_from:                           # int 0..
        time_to:                             # int 0..23
        date_from: JAN                       # JAN | FEB | MAR | APR | MAY | JUN | JUL | AUG | SEP | OCT | NOV | DEC
        date_to: JAN                         # JAN | FEB | MAR | APR | MAY | JUN | JUL | AUG | SEP | OCT | NOV | DEC
        weekday_from: MON                    # MON | TUE | WED | THU | FRI | SAT | SUN
        weekday_to: MON                      # MON | TUE | WED | THU | FRI | SAT | SUN
        uuid:                                # UUID
    rule:
      - enabled: true                        # bool
        description:                         # text
        matches:                             # list: name of a match; required
        join_type:                           # and | or; required
        match_type:                          # if | unless; required
        proxies:                             # list: name of a proxy; required
        uuid:                                # UUID
```

## c_icap

Plugin: os-c-icap

```yaml
c_icap:
  enabled: false                             # bool
  timeout: 300                               # int
  maxkeepaliverequests: 100                  # int
  keepalivetimeout: 600                      # int
  startservers: 3                            # int
  maxservers: 10                             # int
  minsparethreads: 10                        # int
  maxsparethreads: 20                        # int
  threadsperchild: 10                        # int
  maxrequestsperchild: 0                     # int
  listenaddress: "::1"                       # address
  serveradmin:                               # text
  servername:                                # text
  enable_accesslog: true                     # bool
  local_squid: true                          # bool
  antivirus:
    enable_clamav: false                     # bool
    scanfiletypes: [TEXT, DATA, EXECUTABLE, ARCHIVE, GIF, JPEG, MSOFFICE] # list: TEXT | DATA | EXECUTABLE | ARCHIVE | GIF | JPEG | MSOFFICE
    sendpercentdata: 5                       # int
    startsendpercentdataafter: 2M            # text
    allow204responses: true                  # bool
    passonerror: false                       # bool
    maxobjectsize: 5M                        # text
```

## relayd

Plugin: os-relayd

```yaml
relayd:
  enabled: false                             # bool
  interval:                                  # int 1..
  log:                                       # updates | all
  prefork:                                   # int 1..
  timeout:                                   # int 1..
  host:
    - enabled: true                          # bool
      name:                                  # text; required
      address:                               # text; required
      ip_ttl:                                # int 1..
      priority:                              # int 1..
      retry:                                 # int 1..
      uuid:                                  # UUID
  table:
    - name:                                  # text; required
      enabled: true                          # bool
      hosts:                                 # list: name of a host; required
      uuid:                                  # UUID
  tablecheck:
    - name:                                  # text; required
      type: icmp                             # icmp | tcp | tls | send | script | http
      path:                                  # text
      host:                                  # text
      code:                                  # int
      digest:                                # text
      data:                                  # text
      expect:                                # text
      ssl: false                             # bool
      uuid:                                  # UUID
  virtualserver:
    - name:                                  # text; required
      enabled: true                          # bool
      type: relay                            # relay | redirect
      listen_address:                        # text; required
      listen_proto: tcp                      # tcp | udp
      listen_startport:                      # port 1..65535; required
      listen_endport:                        # port 1..65535
      listen_interface:                      # interface
      transport_type: forward                # forward | route
      routing_interface:                     # interface
      transport_table:                       # name of a table; required
      transport_port:                        # port 1..65535
      transport_interval:                    # int 2..
      transport_timeout:                     # int 1..
      transport_tablemode: roundrobin        # hash | least-states | loadbalance | random | roundrobin | source-hash
      transport_tablecheck:                  # name of a tablecheck; required
      backuptransport_table:                 # name of a table
      backuptransport_interval:              # int 2..
      backuptransport_timeout:               # int 1..
      backuptransport_tablecheck:            # name of a tablecheck
      backuptransport_tablemode: roundrobin  # hash | least-states | loadbalance | random | roundrobin | source-hash
      sessiontimeout:                        # int 1..2147483647
      stickyaddress: false                   # bool
      protocol:                              # name of a protocol
      uuid:                                  # UUID
  protocol:
    - name:                                  # text; required
      type: tcp                              # tcp | dns | http
      options:                               # text
      uuid:                                  # UUID
```

## stunnel

Plugin: os-stunnel

```yaml
stunnel:
  enabled: true                              # bool
  chroot: false                              # bool
  enable_ident_server: false                 # bool
  services:
    - enabled: true                          # bool
      accept_port:                           # int 1..65535; required
      accept_address: 127.0.0.1              # address
      connect_address:                       # host name; required
      connect_port:                          # int 1..65535; required
      protocol:                              # imap | ldap | nntp | pop3 | smtp
      cacert:                                # list: certificate
      enable_crl: false                      # bool
      clientmode: false                      # bool
      ciphers: [TLS_AES_128_GCM_SHA256, TLS_AES_256_GCM_SHA384, TLS_CHACHA20_POLY1305_SHA256, ECDHE-ECDSA-AES128-GCM-SHA256, ECDHE-RSA-AES128-GCM-SHA256, ECDHE-ECDSA-AES256-GCM-SHA384, ECDHE-RSA-AES256-GCM-SHA384, ECDHE-ECDSA-CHACHA20-POLY1305, ECDHE-RSA-CHACHA20-POLY1305, DHE-RSA-AES128-GCM-SHA256, DHE-RSA-AES256-GCM-SHA384] # list: text
      servercert:                            # certificate; required
      description:                           # text
      uuid:                                  # UUID
```

## frr

Plugin: os-frr

```yaml
frr:
  enabled: false                             # bool
  manual_config: false                       # bool
  profile: traditional                       # traditional | datacenter
  enablecarp: false                          # bool
  enablesyslog: true                         # bool
  enablesnmp: false                          # bool
  sysloglevel: notifications                 # critical | emergencies | errors | alerts | warnings | notifications | informational | debugging
  fwrules: true                              # bool
  bgp:
    enabled: false                           # bool
    asnumber: 65551                          # int 1..4294967295
    distance:                                # int 1..255
    routerid:                                # IPv4 address
    graceful: false                          # bool
    networkimportcheck: true                 # bool
    enforce_first_as: true                   # bool
    logneighborchanges: false                # bool
    networks:                                # list: network
    bestpath:                                # list: as-path confed | as-path multipath-relax | compare-routerid | peer-type multipath-relax | aigp | med missing-as-worst
    maximumpaths:                            # int 1..128
    maximumpathsibgp:                        # int 1..128
    neighbors:
      - enabled: true                        # bool
        description:                         # text
        address:                             # address; required
        family: [ipv4]                       # list: ipv4 | ipv6
        remote_as_mode:                      # internal | external
        remoteas:                            # int 1..4294967295
        localas:                             # int 1..4294967295
        localasoptions:                      # no-prepend | no-prepend replace-as
        password:                            # text
        weight:                              # int 0..65535
        localip:                             # address
        updatesource:                        # interface
        linklocalinterface:                  # interface
        nexthopself: false                   # bool
        nexthopselfall: false                # bool
        multihop: false                      # bool
        rrclient: false                      # bool
        soft_reconfiguration_inbound: false  # bool
        bfd: false                           # bool
        bfd_strict: false                    # bool
        keepalive:                           # int 1..1000
        holddown:                            # int 3..3000
        connecttimer:                        # int 1..65000
        defaultoriginate: false              # bool
        asoverride: false                    # bool
        removeprivateas:                     # remove-private-AS | remove-private-AS all | remove-private-AS replace-AS | remove-private-AS all replace-AS
        allowas_in:                          # 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | origin
        disable_connected_check: false       # bool
        attributeunchanged:                  # as-path | next-hop | med
        capabilities:                        # list: extended-nexthop | dynamic | fqdn | link-local
        linked_prefixlist_in:                # name of a prefixlist
        linked_prefixlist_out:               # name of a prefixlist
        linked_routemap_in:                  # name of a routemap
        linked_routemap_out:                 # name of a routemap
        peergroup:                           # name of a peergroup
        uuid:                                # UUID
    aspaths:
      - enabled: true                        # bool
        description:                         # text
        number:                              # int 0..4294967295; required
        action:                              # permit | deny; required
        as:                                  # text; required
        uuid:                                # UUID
    prefixlists:
      - enabled: true                        # bool
        description:                         # text
        name:                                # text; required
        version: IPv4                        # IPv4 | IPv6
        seqnumber:                           # int 1..4294967294; required
        action:                              # permit | deny; required
        network:                             # text; required
        uuid:                                # UUID
    communitylists:
      - enabled: true                        # bool
        description:                         # text
        number:                              # int 1..500; required
        seqnumber:                           # int 10..99; required
        action:                              # permit | deny; required
        community:                           # text; required
        uuid:                                # UUID
    routemaps:
      - enabled: true                        # bool
        description:                         # text
        name:                                # text; required
        action:                              # permit | deny; required
        id:                                  # int 1..65535; required
        match:                               # list: name of an aspath
        match2:                              # list: name of a prefixlist
        match3:                              # list: name of a communitylist
        set:                                 # text
        uuid:                                # UUID
    peergroups:
      - enabled: true                        # bool
        name:                                # text; required
        remote_as_mode:                      # internal | external
        remoteas:                            # int 1..4294967295
        family: [ipv4]                       # list: ipv4 | ipv6
        listenranges:                        # list: network
        updatesource:                        # interface
        nexthopself: false                   # bool
        defaultoriginate: false              # bool
        linked_prefixlist_in:                # name of a prefixlist
        linked_prefixlist_out:               # name of a prefixlist
        linked_routemap_in:                  # name of a routemap
        linked_routemap_out:                 # name of a routemap
        uuid:                                # UUID
    redistributions:
      - enabled: true                        # bool
        description:                         # text
        redistribute: connected              # ospf | connected | kernel | rip | static
        linked_routemap:                     # name of a routemap
        uuid:                                # UUID
  ospf:
    enabled: false                           # bool
    carp_demote: false                       # bool
    routerid:                                # IPv4 address
    costreference:                           # int 1..4294967
    logadjacencychanges: false               # bool
    originate: false                         # bool
    originatealways: false                   # bool
    originatemetric:                         # int 0..16777214
    areas:
      - enabled: true                        # bool
        id:                                  # IPv4 address; required
        ranges:                              # list: IPv4 address or network
        linked_prefixlist_in:                # name of a prefixlist
        linked_prefixlist_out:               # name of a prefixlist
        type:                                # stub | stub no-summary | nssa | nssa no-summary
        uuid:                                # UUID
    networks:
      - enabled: true                        # bool
        ipaddr:                              # IPv4 address; required
        area:                                # name of an area; required
        netmask: 24                          # int 0..32
        uuid:                                # UUID
    neighbors:
      - enabled: true                        # bool
        description:                         # text
        address:                             # IPv4 address; required
        pollinterval:                        # int 1..65535
        priority:                            # int 0..255
        uuid:                                # UUID
    interfaces:
      - enabled: true                        # bool
        interfacename:                       # interface; required
        passive: false                       # bool
        authtype:                            # message-digest | plain
        authkey:                             # text
        authkey_id: 1                        # int 1..255
        area:                                # name of an area
        cost:                                # int 1..65535
        cost_demoted:                        # int 1..65535
        carp_depend_on:                      # address of a virtual IP
        hellointerval:                       # int 0..4294967295
        deadinterval:                        # int 0..4294967295
        retransmitinterval:                  # int 0..4294967295
        priority:                            # int 0..4294967295
        bfd: false                           # bool
        networktype:                         # broadcast | non-broadcast | point-to-multipoint | point-to-point
        p2mpoptions:                         # delay-reflood | non-broadcast
        uuid:                                # UUID
    prefixlists:
      - enabled: true                        # bool
        name:                                # text; required
        seqnumber:                           # int 10..99; required
        action:                              # permit | deny; required
        network:                             # text; required
        uuid:                                # UUID
    routemaps:
      - enabled: true                        # bool
        name:                                # text; required
        action:                              # permit | deny; required
        id:                                  # int 10..99; required
        match2:                              # list: name of a prefixlist
        set:                                 # text
        uuid:                                # UUID
    redistributions:
      - enabled: true                        # bool
        description:                         # text
        redistribute: connected              # bgp | connected | kernel | rip | static
        linked_routemap:                     # name of a routemap
        uuid:                                # UUID
  ospf6:
    enabled: false                           # bool
    carp_demote: false                       # bool
    routerid:                                # IPv4 address
    originate: false                         # bool
    originatealways: false                   # bool
    originatemetric:                         # int 0..16777214
    areas:
      - enabled: true                        # bool
        id:                                  # IPv4 address; required
        ranges:                              # list: IPv6 address or network
        linked_prefixlist_in:                # name of a prefixlist
        linked_prefixlist_out:               # name of a prefixlist
        type:                                # nssa | nssa no-summary
        uuid:                                # UUID
    interfaces:
      - enabled: true                        # bool
        interfacename:                       # interface; required
        area:                                # name of an area; required
        passive: false                       # bool
        cost:                                # int 0..4294967295
        cost_demoted:                        # int 1..65535
        carp_depend_on:                      # address of a virtual IP
        hellointerval:                       # int 0..4294967295
        deadinterval:                        # int 0..4294967295
        retransmitinterval:                  # int 0..4294967295
        priority:                            # int 0..4294967295
        bfd: false                           # bool
        networktype:                         # broadcast | point-to-point
        uuid:                                # UUID
    prefixlists:
      - enabled: true                        # bool
        name:                                # text; required
        seqnumber:                           # int 10..99; required
        action:                              # permit | deny; required
        network:                             # text; required
        uuid:                                # UUID
    routemaps:
      - enabled: true                        # bool
        name:                                # text; required
        action:                              # permit | deny; required
        id:                                  # int 10..99; required
        match2:                              # list: name of a prefixlist
        set:                                 # text
        uuid:                                # UUID
    redistributions:
      - enabled: true                        # bool
        description:                         # text
        redistribute: connected              # bgp | connected | kernel | rip | static
        linked_routemap:                     # name of a routemap
        uuid:                                # UUID
  rip:
    enabled: false                           # bool
    version: 2                               # int 1..2
    networks:                                # list: text
    passiveinterfaces:                       # list: interface
    redistribute:                            # list: bgp | connected | kernel | ospf | static
    defaultmetric:                           # int 1..16
  bfd:
    enabled: false                           # bool
    neighbors:
      - enabled: true                        # bool
        description:                         # text
        address:                             # address; required
        multihop: false                      # bool
        localaddress:                        # address
        interfacename:                       # interface
        detect_multiplier: 3                 # int 1..255
        receive_interval: 300                # int 10..4294967
        transmit_interval: 300               # int 10..4294967
        uuid:                                # UUID
  static:
    enabled: false                           # bool
    routes:
      - enabled: true                        # bool
        network:                             # network; required
        gateway:                             # address
        interfacename:                       # interface
        bfd: false                           # bool
        uuid:                                # UUID
```

## upnp

Plugin: os-upnp

```yaml
upnp:
  enabled: false                             # bool
  enable_upnp: false                         # bool
  enable_natpmp: false                       # bool
  ext_iface:                                 # interface; required
  iface_array:                               # list: interface; required
  stun_host:                                 # host name
  stun_port:                                 # port
  overridewanip:                             # IPv4 address
  overridesubnet:                            # int 1..32
  allow_third_party_mapping:                 # 0 | 1 | upnp-igd | pcp
  sysuptime: false                           # bool
  log_level:                                 # info | debug
  logpackets: false                          # bool
  upnp_igd_compat:                           # igdv1 | igdv2
  download:                                  # int 1..
  upload:                                    # int 1..
  friendly_name:                             # text
  permdefault: false                         # bool
  default_min_port:                          # port
  ipv6_disable: false                        # bool
  acl:                                       # list: text
```

## mdns_repeater

Plugin: os-mdns-repeater

```yaml
mdns_repeater:
  enabled: false                             # bool
  enablecarp: false                          # bool
  interfaces: [lan]                          # list: interface
  blocklist:                                 # list: IPv4 network
```

## igmp_proxy

Plugin: os-igmp-proxy

```yaml
igmp_proxy:
  - ifname:                                  # interface; required
    type:                                    # upstream | downstream; required
    threshold:                               # int 1..255
    address:                                 # list: IPv4 network
    description:                             # text
```

## tayga

Plugin: os-tayga

```yaml
tayga:
  enabled: false                             # bool
  v4address: 192.168.255.1                   # IPv4 address
  v4destination: 192.168.254.1               # IPv4 address
  v6address:                                 # IPv6 address
  v6destination: "2001:db8:1:ffff::1"        # IPv6 address
  v6prefix: "64:ff9b::/96"                   # IPv6 address or network
  v4pool: 192.168.255.0/24                   # IPv4 address or network
  v6routedisabled: false                     # bool
  static_mappings:
    - enabled: true                          # bool
      v4:                                    # IPv4 address or network; required
      v6:                                    # IPv6 address or network; required
      description:                           # text
      uuid:                                  # UUID
```

## isc_dhcp

Plugin: os-isc-dhcp

```yaml
isc_dhcp:
  dhcp4:
    wan:                                     # wan, lan, opt1, opt2, ...
      enabled: false                         # bool
      gateway:                               # address | none
      domain:                                # host name
      domainsearchlist:                      # list: host name
      dnsserver:                             # list: IPv4 address
      ntpserver:                             # list: IPv4 address
      winsserver:                            # list: IPv4 address
      defaultleasetime:                      # int 60..
      maxleasetime:                          # int 60..
      interface_mtu:                         # int 68..65535
      denyunknown: false                     # bool
      ignoreuids: false                      # bool
      mac_allow:                             # list: text
      mac_deny:                              # list: text
      ddnsupdate: false                      # bool
      ddnsdomain:                            # host name
      ddnsdomainprimary:                     # IPv4 address
      ddnsdomainkeyname:                     # text
      ddnsdomainkey:                         # Base64
      ddnsdomainalgorithm:                   # hmac-md5 | hmac-sha512
      tftp:                                  # text
      bootfilename:                          # text
      ldap:                                  # text
      netboot: false                         # bool
      nextserver:                            # IPv4 address
      filename:                              # text
      rootpath:                              # text
      staticarp: false                       # bool
      failover_peerip:                       # IPv4 address
      failover_split:                        # int 0..256
      minsecs:                               # int 0..255
      filename32:                            # text
      filename64:                            # text
      filename32arm:                         # text
      filename64arm:                         # text
      filenameipxe:                          # text
      wpad: false                            # bool
      omapi: false                           # bool
      omapiport:                             # port
      omapialgorithm:                        # hmac-md5 | hmac-sha1 | hmac-sha224 | hmac-sha256 | hmac-sha384 | hmac-sha512
      omapikey:                              # Base64
      range:
        from:                                # IPv4 address; required
        to:                                  # IPv4 address; required
      numberoptions:
        - number:                            # int 1..254; required
          type:                              # text | string | boolean | unsigned integer 8 | unsigned integer 16 | unsigned integer 32 | signed integer 8 | signed integer 16 | signed integer 32 | ip-address
          value:                             # text; required
      pool:
        - description:                       # text
          gateway:                           # address | none
          domain:                            # host name
          domainsearchlist:                  # list: host name
          dnsserver:                         # list: IPv4 address
          ntpserver:                         # list: IPv4 address
          winsserver:                        # list: IPv4 address
          defaultleasetime:                  # int 60..
          maxleasetime:                      # int 60..
          interface_mtu:                     # int 68..65535
          denyunknown: false                 # bool
          ignoreuids: false                  # bool
          mac_allow:                         # list: text
          mac_deny:                          # list: text
          ddnsupdate: false                  # bool
          ddnsdomain:                        # host name
          ddnsdomainprimary:                 # IPv4 address
          ddnsdomainkeyname:                 # text
          ddnsdomainkey:                     # Base64
          ddnsdomainalgorithm:               # hmac-md5 | hmac-sha512
          tftp:                              # text
          bootfilename:                      # text
          ldap:                              # text
          netboot: false                     # bool
          nextserver:                        # IPv4 address
          filename:                          # text
          rootpath:                          # text
          range:
            from:                            # IPv4 address; required
            to:                              # IPv4 address; required
      staticmap:
        - mac:                               # MAC address
          cid:                               # text
          ipaddr:                            # IPv4 address
          hostname:                          # text
          description:                       # text
          filename:                          # text
          rootpath:                          # text
          arp_table_static_entry: false      # bool
          gateway:                           # address | none
          domain:                            # host name
          domainsearchlist:                  # list: host name
          dnsserver:                         # list: IPv4 address
          ntpserver:                         # list: IPv4 address
          winsserver:                        # list: IPv4 address
          defaultleasetime:                  # int 60..
          maxleasetime:                      # int 60..
          ddnsdomain:                        # host name
          tftp:                              # text
          bootfilename:                      # text
  dhcp6:
    wan:                                     # wan, lan, opt1, opt2, ...
      enabled: false                         # bool
      domainsearchlist:                      # list: host name
      dnsserver:                             # list: IPv6 address
      ntpserver:                             # list: IPv6 address
      defaultleasetime:                      # int 60..
      maxleasetime:                          # int 60..
      minsecs:                               # int 0..255
      ddnsupdate: false                      # bool
      ddnsdomain:                            # host name
      ddnsdomainprimary:                     # IPv6 address
      ddnsdomainkeyname:                     # text
      ddnsdomainkey:                         # Base64
      ddnsdomainalgorithm:                   # hmac-md5 | hmac-sha512
      netboot: false                         # bool
      bootfile_url:                          # URL
      range:
        from:                                # IPv6 address
        to:                                  # IPv6 address
      prefixrange:
        from:                                # IPv6 address
        to:                                  # IPv6 address
        prefixlength:                        # int 48..64
      numberoptions:
        - number:                            # int 1..65535; required
          type:                              # text | string | boolean | unsigned integer 8 | unsigned integer 16 | unsigned integer 32 | signed integer 8 | signed integer 16 | signed integer 32 | ip-address
          value:                             # text; required
      staticmap:
        - duid:                              # text; required
          ipaddrv6:                          # IPv6 address
          hostname:                          # text
          description:                       # text
          domainsearchlist:                  # list: host name
          filename:                          # text
          rootpath:                          # text
```

## tailscale

Plugin: os-tailscale

```yaml
tailscale:
  enabled: false                             # bool
  login_timeout: 10                          # int
  listen_port: 41641                         # port
  accept_dns: true                           # bool
  advertise_exit_node: false                 # bool
  use_exit_node:                             # address of the exit node
  accept_subnet_routes: false                # bool
  enable_ssh: false                          # bool
  disable_snat: false                        # bool
  subnets:
    - subnet:                                # network; required
      description:                           # text
      uuid:                                  # UUID
  authentication:
    login_server: "https://controlplane.tailscale.com" # URL
    pre_auth_key:                            # text
```

## zerotier

Plugin: os-zerotier

```yaml
zerotier:
  enabled: false                             # bool
  localconf:                                 # text
  networks:
    - enabled: false                         # bool
      network_id:                            # text; required
      description:                           # text
      uuid:                                  # UUID
```

## netbird

Plugin: os-netbird

```yaml
netbird:
  enabled: false                             # bool
  wireguard_port: 51820                      # int 1..65535
  ipmapping:                                 # text
  firewall:
    allow_config: true                       # bool
    block_inbound_connection: false          # bool
  ssh:
    enabled: false                           # bool
    enable_root: false                       # bool
    enable_sftp: false                       # bool
    enable_local_port_forwarding: false      # bool
    enable_remote_port_forwarding: false     # bool
    enable_auth: true                        # bool
  dns:
    enabled: true                            # bool
  routing:
    access_lan: true                         # bool
    accept_client_routes: true               # bool
    accept_server_routes: true               # bool
  postquantum:
    enable_rosenpass: false                  # bool
    rosenpass_permissive: false              # bool
  syslog:
    log_level: info                          # fatal | error | warn | info | debug | trace
  authentication:
    management_url: "https://api.netbird.io" # URL
    setup_key:                               # text
```

## tinc

Plugin: os-tinc

```yaml
tinc:
  networks:
    - id:                                    # int 1..; automatic
      name:                                  # text; required
      hostname:                              # text; required
      extaddress:                            # list: host name
      extport: 655                           # int 1..65535
      intaddress:                            # address or network; required
      subnet:                                # list: network
      pingtimeout: 5                         # int 1..65535
      strict_subnets: false                  # bool
      disablesubnetroutes: false             # bool
      privkey:                               # text; required
      pubkey:                                # text; required
      cipher: aes-256-cbc                    # text
      mode: router                           # router | switch
      pmtu_discovery: true                   # bool
      enabled: true                          # bool
      debuglevel: d0                         # d0 | d1 | d2 | d3 | d4 | d5
      uuid:                                  # UUID
  hosts:
    - network:                               # name of a network; required
      hostname:                              # text; required
      extport: 655                           # int 1..65535
      extaddress:                            # list: host name
      subnet:                                # list: network
      pubkey:                                # text; required
      cipher: aes-256-cbc                    # text
      connect_to: true                       # bool
      enabled: true                          # bool
      uuid:                                  # UUID
```

## openconnect

Plugin: os-openconnect

```yaml
openconnect:
  enabled: false                             # bool
  server:                                    # text; required
  user:                                      # text; required
  password:                                  # text; required
  servercert:                                # text
  hash: sha256                               # sha256 | sha1 | pin-sha256
  group:                                     # text
  clientcertificate:                         # certificate
  tokenmode:                                 # rsa | totp | hotp | oidc
  tokensecret:                               # text
  allowinsecure: false                       # bool
  protocol: anyconnect                       # anyconnect | nc | pulse | gp | f5 | fortinet | array
```

## cloudflared

Plugin: os-cloudflared

```yaml
cloudflared:
  enabled: false                             # bool
  token:                                     # text; required
  protocol: auto                             # auto | quic | http2
  post_quantum: false                        # bool
  quic_disable_pmtu_discovery: false         # bool
  edge_ip_version:                           # 4 | 6
  log_level: info                            # info | debug | warn | error | fatal
```

## ddclient

Plugin: os-ddclient

```yaml
ddclient:
  enabled: true                              # bool
  verbose: false                             # bool
  allowipv6: false                           # bool
  daemon_delay: 300                          # int 1..86400
  backend: opnsense                          # ddclient | opnsense
  accounts:
    - enabled: true                          # bool
      service:                               # allinkl | aws | azure | changeip | cloudflare | cloudns | custom | desec-v4 | desec-v6 | digitalocean | dinahosting | dns-o-matic | dnsexit2 | dnsmadeeasy | dnspark | dnspodcn | domeneshop | dondominio | dslreports1 | duckdns | dyndns2 | dynu | easydns | freedns | freemyip | gandi | godaddy | googledomains | he-net | he-net-tunnel | hetzner | hetzner-legacy | hosting1984 | hostinger | inwx | ionos-v4 | ionos-v6 | keysystems | loopia | mythicdyn | namecheap | netcup | nfsn | njalla | noip | nsupdatev4 | nsupdatev6 | ovh | porkbun | powerdns | regfishde | servercow | sitelutions | spdyn | strato | woima | yandex | zoneedit1; required
      protocol:                              # dyndns1 | dyndns2 | get | post | put
      server:                                # text
      username:                              # text
      password:                              # text
      resource_id:                           # text
      hostnames:                             # list: host name; required
      wildcard: false                        # bool
      zone:                                  # host name
      checkip:                               # web_akamai | akamai-ipv4 | akamai-ipv6 | web_cloudflare | cloudflare-ipv4 | cloudflare-ipv6 | dns_cloudflare-dns | dynu-ipv4 | dynu-ipv6 | web_freedns | web_he | web_icanhazip | web_ipify-ipv4 | web_ipify-ipv6 | web_loopia | web_myonlineportal | web_noip-ipv4 | web_noip-ipv6 | web_nsupdate.info-ipv4 | web_nsupdate.info-ipv6 | web_zoneedit | if | if6; required
      dynipv6host:                           # text
      checkip_timeout: 10                    # int 10..60
      force_ssl: true                        # bool
      ttl: 300                               # int 1..604800
      interface:                             # interface
      description:                           # text
      uuid:                                  # UUID
```

## rfc2136

Plugin: os-rfc2136

```yaml
rfc2136:
  - enabled: true                            # bool
    interface:                               # interface; required
    host:                                    # host name; required
    recordtype:                              # A | AAAA
    ttl: 60                                  # int 1..
    keyname:                                 # text; required
    keyalgo:                                 # hmac-md5 | hmac-sha1 | hmac-sha224 | hmac-sha256 | hmac-sha384 | hmac-sha512
    keydata:                                 # Base64; required
    server:                                  # host name
    usetcp: false                            # bool
    usepublicip: false                       # bool
    description:                             # text
```

## freeradius

Plugin: os-freeradius

```yaml
freeradius:
  enabled: false                             # bool
  vlanassign: false                          # bool
  fallbackvlan_enabled: false                # bool
  fallbackvlan_any_service: false            # bool
  fallbackvlan_id:                           # int 1..4096
  fallback_tunnel_password:                  # text
  ldap_enabled: false                        # bool
  exos: false                                # bool
  wispr: false                               # bool
  chillispot: false                          # bool
  mikrotik: false                            # bool
  sqlite: false                              # bool
  sessionlimit: false                        # bool
  log_destination: files                     # files | syslog
  log_authentication_request: false          # bool
  log_authbadpass: false                     # bool
  log_authgoodpass: false                    # bool
  dhcpenabled: false                         # bool
  dhcplistenip:                              # address
  mysql: false                               # bool
  mysqlserver: 127.0.0.1                     # host name
  mysqlport: 3306                            # port
  mysqluser: radius                          # text
  mysqlpassword: radpass                     # text
  mysqldb: radius                            # text
  fallbackproxy: false                       # bool
  users:
    - enabled: true                          # bool
      username:                              # text; required
      password:                              # text; required
      passwordencryption: Cleartext-Password # Cleartext-Password | NT-Password
      description:                           # text
      ip:                                    # text
      subnet:                                # text
      route:                                 # list: text
      ip6:                                   # address or network
      vlan:                                  # int 1..4096
      logintime:                             # text
      simuse:                                # int 0..1024
      exos_vlan_untagged:                    # int ..4096
      exos_vlan_tagged:                      # list: text
      exos_policy:                           # text
      wispr_bw_min_up:                       # int
      wispr_bw_max_up:                       # int
      wispr_bw_min_down:                     # int
      wispr_bw_max_down:                     # int
      chillispot_bw_max_up:                  # int
      chillispot_bw_max_down:                # int
      mikrotik_vlan_id_number:               # int
      mikrotik_vlan_id_type:                 # int
      sessionlimit_max_session_limit:        # int
      servicetype:                           # list: 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19
      linked_av_pair:                        # list: name of an avpair
      tunnel_password:                       # text
      uuid:                                  # UUID
  clients:
    - enabled: true                          # bool
      name:                                  # text; required
      secret:                                # text; required
      ip:                                    # address or network; required
      require_ma: false                      # bool
      uuid:                                  # UUID
  eap:
    default_eap_type: md5                    # md5 | pwd | mschapv2 | peap | tls | ttls
    default_eap_ttls_type: md5               # md5 | gtc | mschapv2 | tls
    elliptic_curve: prime256v1               # prime256v1 | secp384r1
    enable_client_cert: false                # bool
    ca:                                      # list: certificate
    certificate:                             # certificate
    enable_pwd: false                        # bool
    pwd_serverid: "theserver@example.com"    # text
    crl:                                     # certificate
    check_tls_names: false                   # bool
    tls_min_version: 1.0                     # 1.0 | 1.1 | 1.2 | 1.3
    tls_max_version: 1.3                     # 1.0 | 1.1 | 1.2 | 1.3
  ldap:
    innertunnel: false                       # bool
    protocol: LDAPS                          # LDAP | LDAPS
    server:                                  # text
    serverport:                              # text
    ldapcert:                                # certificate
    ldapstarttls: false                      # bool
    identity:                                # text
    password:                                # text
    base_dn: "dc=example,dc=domain,dc=com"   # text
    user_filter: "(uid=%{%{Stripped-User-Name}:-%{User-Name}})" # text
    group_filter: (objectClass=posixGroup)   # text
    group_membership_mode: attribute         # attribute | filter
  ldap_groups:
    - enabled: true                          # bool
      ldapgroupname:                         # text; required
      vlan:                                  # int 1..4096
      uuid:                                  # UUID
  avpairs:
    - enabled: true                          # bool
      name:                                  # text; required
      operator:                              # text; required
      value:                                 # text; required
      uuid:                                  # UUID
  proxy:
    homeservers:
      - enabled: true                        # bool
        name:                                # text; required
        type: auth                           # auth | acct | authacct | coa
        addresstype: ipv4                    # ipv4 | ipv6 | virtual_server
        ipaddr:                              # text
        ipaddr6:                             # text
        virtualserver:                       # text
        port: 1812                           # int 1..65535
        proto: udp                           # udp | tcp
        secret: testing123                   # text
        sourceip:                            # text
        response_window: 20                  # int 5..60
        no_response_fail: false              # bool
        zombieperiod: 40                     # int 20..120
        reviveinterval: 120                  # int 60..3600
        statuscheck: status-server           # none | status-server | request
        checkinterval: 30                    # int 6..120
        numanswersalive: 3                   # int 3..10
        max_outstanding: 65536               # int
        limit_maxconnections: 16             # int
        limit_maxrequests: 0                 # int
        limit_lifetime: 0                    # int
        limit_idletimeout: 0                 # int
        uuid:                                # UUID
    homeserverpools:
      - enabled: true                        # bool
        name:                                # text; required
        type: fail-over                      # fail-over | load-balance | client-balance | client-port-balance | keyed-balance
        virtualserver:                       # text
        homeservers: [localhost]             # list: text
        fallback:                            # text
        uuid:                                # UUID
    realms:
      - enabled: true                        # bool
        name:                                # text; required
        auth_pool:                           # text
        acct_pool:                           # text
        nostrip: false                       # bool
        uuid:                                # UUID
  dhcp:
    - enabled: true                          # bool
      dns:                                   # list: text; required
      netmask:                               # address; required
      gatewayip:                             # address; required
      uuid:                                  # UUID
  leases:
    - enabled: true                          # bool
      mac:                                   # text; required
      ip:                                    # address; required
      uuid:                                  # UUID
```

## crowdsec

Plugin: os-crowdsec

```yaml
crowdsec:
  agent_enabled: true                        # bool
  lapi_enabled: true                         # bool
  firewall_bouncer_enabled: true             # bool
  lapi_manual_configuration: false           # bool
  lapi_listen_address: 127.0.0.1             # address
  lapi_listen_port: 8080                     # port
  rules_enabled: true                        # bool
  rules_log: false                           # bool
  rules_tag:                                 # text
  enroll_key:                                # text
  crowdsec_firewall_verbose: false           # bool
```

## clamav

Plugin: os-clamav

```yaml
clamav:
  enabled: false                             # bool
  fc_enabled: false                          # bool
  enabletcp: true                            # bool
  maxthreads: 10                             # int
  maxqueue: 100                              # int
  idletimeout: 30                            # int
  maxdirrecursion: 20                        # int
  followdirsym: false                        # bool
  followfilesym: false                       # bool
  scanpe: true                               # bool
  scanelf: true                              # bool
  detectbroken: false                        # bool
  scanole2: true                             # bool
  ole2blockmarcros: false                    # bool
  scanpdf: true                              # bool
  scanswf: true                              # bool
  scanxmldocs: true                          # bool
  scanhwp3: true                             # bool
  scanmailfiles: true                        # bool
  scanhtml: true                             # bool
  scanarchive: true                          # bool
  arcblockenc: false                         # bool
  maxscansize: 100M                          # text
  maxfilesize: 25M                           # text
  maxrecursion: 16                           # int
  maxfiles: 10000                            # int
  logverbose: false                          # bool
  fc_logverbose: false                       # bool
  fc_databasemirror: database.clamav.net     # text
  fc_timeout: 60                             # text
  fc_malwareexpert: false                    # bool
  fc_blurl: false                            # bool
  fc_jurlbla: false                          # bool
  fc_bofhland: false                         # bool
  urls:
    - enabled: true                          # bool
      name:                                  # text; required
      link:                                  # text; required
      uuid:                                  # UUID
```

## maltrail

Plugin: os-maltrail

```yaml
maltrail:
  heuristics: true                           # bool
  checkhostheader: false                     # bool
  updateperiod: 86400                        # int
  adminpassword: 9ab3cd9d67bf49d01f6a2e33d0bd9bc804ddbe6ce1ff5d219c42624851db5dbc # password or its SHA-256 hash
  monitorinterface:                          # list: interface
  whitelist:                                 # list: text
  server:
    enabled: false                           # bool
    addblocklistalias: false                 # bool
    listenaddress: 0.0.0.0                   # host name
    listenport: 8338                         # port
    loglistenaddress:                        # host name
    loglistenport:                           # port
  sensor:
    enabled: false                           # bool
    captureall: false                        # bool
    capturebuffer:                           # int 10..1000
    remoteserver:                            # host name
    remoteport: 8337                         # port
    syslogserver:                            # host name
    syslogport: 514                          # port
```

## wazuh_agent

Plugin: os-wazuh-agent

```yaml
wazuh_agent:
  enabled: true                              # bool
  server_address:                            # host name; required
  agent_name:                                # host name
  protocol: tcp                              # tcp | udp
  port: 1514                                 # int 1..65536
  debug_level: 0                             # 0 | 1 | 2
  auth:
    password:                                # text
    port: 1515                               # int 1..65536
  logcollector:
    remote_commands: true                    # bool
    syslog_programs:                         # list: text
    suricata_eve_log: true                   # bool
  rootcheck:
    enabled: true                            # bool
  syscollector:
    enabled: true                            # bool
  syscheck:
    enabled: true                            # bool
  active_response:
    enabled: true                            # bool
    remote_commands: true                    # bool
    fw_alias_ignore:                         # name of an alias
    repeated_offenders:                      # text
```

## tor

Plugin: os-tor

```yaml
tor:
  enabled: false                             # bool
  socks_listen_ip:                           # list: interface
  socks_listen_port: 9050                    # int 0..65535
  control_port: 9051                         # int 1..65535
  control_port_password:                     # text
  enablelogfile: false                       # bool
  dormant_canceled_by_startup: false         # bool
  logfilelevel: notice                       # err | warn | notice | info | debug
  enablesyslog: false                        # bool
  sysloglevel: notice                        # err | warn | notice | info | debug
  scheduler: KISTLiteVanilla                 # KISTLiteVanilla | VanillaKISTLite | KISTLite | Vanilla
  fascist_firewall: false                    # bool
  fascist_firewall_ports: [80, 443]          # list: text
  enable_transparent: false                  # bool
  transparent_port: 9040                     # int 0..65535
  transparent_dns: 9053                      # int 0..65535
  transparent_ip_pool: 172.29.0.0/16         # address or network
  dns_map_hosts: false                       # bool
  max_memory_in_queues:                      # int 0..
  client_authentications:
    - enabled: true                          # bool
      onion_service:                         # text; required
      auth_cookie:                           # text; required
      uuid:                                  # UUID
  relay:
    enabled: false                           # bool
    dir_frontpage: false                     # bool
    host:                                    # text
    hostv6:                                  # text
    outboundbind:                            # text
    outboundbindv6:                          # text
    port: 9001                               # int 0..65535
    directory_port:                          # int 1..65535
    address:                                 # text
    nick:                                    # text
    contact_info:                            # text
    family:                                  # text
    bandwithrate:                            # int
    bandwithburst:                           # int
    relay: false                             # bool
    exitrejectprivateip: true                # bool
    publish: false                           # bool
    exitenabled: false                       # bool
    exitipv6: false                          # bool
    exitrejectlocalif: true                  # bool
  exit_policies:
    - enabled: true                          # bool
      type: both                             # both | v4 | v6
      network:                               # address or network; required
      startport:                             # int 1..65535
      endport:                               # int 1..65535
      action: accept                         # accept | reject
      uuid:                                  # UUID
  socks_policies:
    - enabled: true                          # bool
      type: v6                               # v4 | v6
      network:                               # address or network; required
      action: accept                         # accept | reject
      uuid:                                  # UUID
  hidden_services:
    - enabled: true                          # bool
      name:                                  # text; required
      type: basic                            # basic | stealth
      clients:                               # list: text
      uuid:                                  # UUID
  hidden_service_acls:
    - enabled: true                          # bool
      hiddenservice:                         # name of a service; required
      port: 80                               # int 1..65535
      target_host: 127.0.0.1                 # address or network
      target_port: 80                        # int 1..65535
      uuid:                                  # UUID
```

## telegraf

Plugin: os-telegraf

```yaml
telegraf:
  enabled: false                             # bool
  wheelgroup: false                          # bool
  interval: 10                               # int
  roundinterval: true                        # bool
  metric_batch_size: 1000                    # int
  metric_buffer_limit: 10000                 # int
  collection_jitter: 0                       # int
  flush_interval: 10                         # int
  flush_jitter: 0                            # int
  hostname:                                  # text
  omit_hostname: false                       # bool
  quiet: true                                # bool
  debug: false                               # bool
  input:
    cpu: true                                # bool
    cpu_percpu: true                         # bool
    cpu_totalcpu: true                       # bool
    collect_cpu_time: false                  # bool
    disk: true                               # bool
    disk_mount_points:                       # text
    disk_ignore_fs:                          # list: text
    diskio: true                             # bool
    internet_speed: false                    # bool
    internet_speed_saving: false             # bool
    internet_speed_interval: 360             # int
    mem: true                                # bool
    processes: true                          # bool
    swap: false                              # bool
    system: true                             # bool
    network: false                           # bool
    pf: false                                # bool
    ping: false                              # bool
    ping_count:                              # int
    ping_hosts:                              # list: text
    ping6: false                             # bool
    ping6_count:                             # int
    ping6_hosts:                             # list: text
    haproxy: false                           # bool
    zfs: false                               # bool
    ntpq: false                              # bool
    ntpq_dns_lookup: false                   # bool
    intrusion_detection_alerts: false        # bool
    unbound: false                           # bool
    apcupsd: false                           # bool
    apcupsd_server:                          # text
  output:
    influx_enable: false                     # bool
    influx_url:                              # text
    influx_database:                         # text
    influx_timeout: 5                        # int
    influx_name_prefix:                      # text
    influx_username:                         # text
    influx_password:                         # text
    influx_insecure_skip_verify: false       # bool
    graphite_enable: false                   # bool
    graphite_server:                         # text
    graphite_prefix:                         # text
    graphite_template:                       # text
    graphite_ssl_disable: false              # bool
    graphite_verify: false                   # bool
    graphite_tagsupport: false               # bool
    graylog_enable: false                    # bool
    graylog_server:                          # text
    elastic_enable: false                    # bool
    elastic_url:                             # text
    elastic_username:                        # text
    elastic_password:                        # text
    elastic_timeout: 5                       # int
    elastic_indexname: "telegraf-%Y.%m.%d"   # text
    prometheus_enable: false                 # bool
    prometheus_listen: 9273                  # port
    prometheus_exclude:                      # list: text
    prometheus_stringaslabel: true           # bool
    influx_v2_enable: false                  # bool
    influx_v2_url:                           # text
    influx_v2_token:                         # text
    influx_v2_organization:                  # text
    influx_v2_bucket:                        # text
    influx_v2_insecure_skip_verify: false    # bool
    influx_v2_timeout: 5                     # int
    datadog_enable: false                    # bool
    datadog_url:                             # text
    datadog_apikey:                          # text
    mqtt_enable: false                       # bool
    mqtt_topic_prefix:                       # text
    mqtt_topic:                              # text
    mqtt_servers:                            # list: text
    mqtt_insecure_skip_verify: false         # bool
    mqtt_client_id:                          # text
    mqtt_qos: 2                              # 0 | 1 | 2
    mqtt_retain: false                       # bool
    mqtt_timeout: 5                          # int
    mqtt_username:                           # text
    mqtt_password:                           # text
    mqtt_layout: non-batch                   # non-batch | batch | field
    mqtt_data_format: influx                 # carbon2 | cloudevents | csv | graphite | influx | json | msgpack | nowmetric | prometheus | prometheusremotewrite | splunkmetric | wavefront
    opentelemetry_enable: false              # bool
    opentelemetry_server:                    # text
    opentelemetry_insecure_skip_verify: false # bool
    opentelemetry_timeout: 5                 # int
    opentelemetry_compression: gzip          # gzip | none
    opentelemetry_header_name:               # text
    opentelemetry_header_value:              # text
  keys:
    - enabled: true                          # bool
      name:                                  # text
      value:                                 # text
      uuid:                                  # UUID
```

## node_exporter

Plugin: os-node_exporter

```yaml
node_exporter:
  enabled: false                             # bool
  listenaddress: 0.0.0.0                     # address
  listenport: 9100                           # port
  cpu: false                                 # bool
  exec: false                                # bool
  filesystem: false                          # bool
  loadavg: false                             # bool
  meminfo: false                             # bool
  netdev: false                              # bool
  time: false                                # bool
  devstat: false                             # bool
  ntp: false                                 # bool
  zfs: false                                 # bool
```

## net_snmp

Plugin: os-net-snmp

```yaml
net_snmp:
  enabled: false                             # bool
  community:                                 # text
  syslocation:                               # text
  syscontact:                                # text
  l3visibility: false                        # bool
  versionoid: false                          # bool
  enableagentx: false                        # bool
  enableobservium: false                     # bool
  listen:                                    # list: address
  users:
    - enabled: true                          # bool
      username:                              # text; required
      password:                              # text; required
      enckey:                                # text; required
      readwrite: false                       # bool
      uuid:                                  # UUID
```

## netdata

Plugin: os-netdata

```yaml
netdata:
  enabled: false                             # bool
  listen: 127.0.0.1                          # host name
  port: 19999                                # port
```

## ntopng

Plugin: os-ntopng

```yaml
ntopng:
  enabled: false                             # bool
  interface:                                 # list: interface
  httpport: 3000                             # port
  httpsport:                                 # port
  cert:                                      # certificate
  dnsmode:                                   # 0 | 1 | 2 | 3
```

## lldpd

Plugin: os-lldpd

```yaml
lldpd:
  enabled: false                             # bool
  cdp: false                                 # bool
  fdp: false                                 # bool
  edp: false                                 # bool
  sonmp: false                               # bool
  agentx: false                              # bool
  interface:                                 # text
```

## zabbix_proxy

Plugin: os-zabbix8-proxy, os-zabbix74-proxy, os-zabbix7-proxy, os-zabbix6-proxy

```yaml
zabbix_proxy:
  enabled: false                             # bool
  proxymode: false                           # bool
  remotecommands: false                      # bool
  server:                                    # text
  serverport:                                # text
  hostname: Zabbix proxy                     # text
  listenport:                                # text
  listenip:                                  # list: address
  sourceip:                                  # address
  listenbacklog:                             # int 0..2147483647
  startpollers:                              # text
  startipmipollers:                          # int
  startpollersunreachable:                   # int
  startagentpollers:                         # int 0..1000
  maxconcurrentchecksperpoller:              # int 1..1000
  starttrappers:                             # int
  startpingers:                              # int
  startdiscoverers:                          # int
  startvmwarecollectors:                     # int
  starthttppollers:                          # int
  cachesize:                                 # text
  historycachesize:                          # text
  historyindexcachesize:                     # text
  proxyofflinebuffer:                        # int 1..720
  timeout:                                   # int
  configfrequency:                           # int
  datasenderfrequency:                       # int
  statsip:                                   # list: address or network
  vmwarecachesize:                           # text
  vmwarefrequency:                           # int 10..86400
  vmwareperffrequency:                       # int 10..86400
  vmwaretimeout:                             # int 1..300
  syslog_enable: false                       # bool
  log_file_size: 100                         # int 1..1024
  debug_level: val_3                         # val_0 | val_1 | val_2 | val_3 | val_4 | val_5
  encryption: false                          # bool
  encryptionidentity:                        # text
  encryptionpsk:                             # text
```

## postfix

Plugin: os-postfix

```yaml
postfix:
  enabled: false                             # bool
  myhostname:                                # text
  mydomain:                                  # text
  myorigin:                                  # text
  inet_interfaces: all                       # text
  inet_port: 25                              # port
  ip_version: all                            # all | ipv4 | ipv6
  bind_address:                              # IPv4 address
  bind_address6:                             # IPv6 address
  mynetworks: [127.0.0.0/8, "[::ffff:127.0.0.0]/104", "[::1]/128"] # list: text
  banner:                                    # text
  message_size_limit: 51200000               # int
  masquerade_domains:                        # list: text
  tls_server_compatibility: intermediate     # modern | intermediate | old
  tls_client_compatibility: intermediate     # modern | intermediate | old
  tlswrappermode: false                      # bool
  certificate:                               # certificate
  ca:                                        # certificate
  smtpclient_security: may                   # none | may | encrypt | dane
  relayhost:                                 # text
  smtpauth_enabled: false                    # bool
  smtpauth_user:                             # text
  smtpauth_password:                         # text
  enforce_recipient_check: false             # bool
  extensive_helo_restrictions: false         # bool
  extensive_sender_restrictions: false       # bool
  reject_unknown_client_hostname: false      # bool
  reject_non_fqdn_helo_hostname: false       # bool
  reject_invalid_helo_hostname: false        # bool
  reject_unknown_helo_hostname: false        # bool
  reject_unauth_pipelining: true             # bool
  reject_unknown_sender_domain: true         # bool
  reject_unknown_recipient_domain: true      # bool
  reject_non_fqdn_sender: true               # bool
  reject_non_fqdn_recipient: true            # bool
  permit_sasl_authenticated: true            # bool
  permit_tls_clientcerts: true               # bool
  permit_mynetworks: true                    # bool
  reject_unauth_destination: true            # bool
  reject_unverified_recipient: false         # bool
  delay_warning_time:                        # int 0..24
  antispam:
    enable_rspamd: false                     # bool
    default_action: accept                   # accept | tempfail
  domains:
    - enabled: true                          # bool
      domainname:                            # text; required
      destination:                           # text
      uuid:                                  # UUID
  recipients:
    - enabled: true                          # bool
      address:                               # text; required
      action:                                # OK | REJECT; required
      uuid:                                  # UUID
  recipient_bccs:
    - enabled: true                          # bool
      from:                                  # text; required
      to:                                    # list: text; required
      uuid:                                  # UUID
  senders:
    - enabled: true                          # bool
      address:                               # text; required
      action:                                # OK | REJECT; required
      uuid:                                  # UUID
  sender_bccs:
    - enabled: true                          # bool
      from:                                  # text; required
      to:                                    # list: text; required
      uuid:                                  # UUID
  sender_canonicals:
    - enabled: true                          # bool
      from:                                  # text; required
      to:                                    # list: text; required
      uuid:                                  # UUID
  header_checks:
    - enabled: true                          # bool
      expression:                            # text; required
      filter:                                # WHILE_DELIVERING | WHILE_RECEIVING; required
      uuid:                                  # UUID
  addresses:
    - enabled: true                          # bool
      from:                                  # text; required
      to:                                    # list: text; required
      uuid:                                  # UUID
```

## rspamd

Plugin: os-rspamd

```yaml
rspamd:
  enabled: false                             # bool
  enable_redis_plugin: false                 # bool
  enable_bayes_autolearn: false              # bool
  rejectscore:                               # int 1..999
  headerscore:                               # int 1..999
  greylistscore:                             # int 1..999
  subjectscore:                              # int 1..999
  rewritesubject:                            # text
  historyrows: 200                           # int 1..100000
  nameserver: [127.0.0.1]                    # list: host name
  milter_headers:
    enabled: false                           # bool
    enable_extended_spam_headers: false      # bool
    enable_authentication_results: false     # bool
    enable_spamd_bar: false                  # bool
    skip_local: false                        # bool
    skip_authenticated: false                # bool
    extended_headers_rcpt:                   # list: text
  graylist:
    expire:                                  # int 1..
    timeout:                                 # int 1..
    max_data_len:                            # int
    ipv4mask: 19                             # int 1..32
    ipv6mask: 64                             # int 1..128
    whitelist_ip:                            # list: text
  dkim:
    cache_size:                              # int 1..
    cache_expire:                            # int 1..
    time_jitter:                             # int 1..
    trusted_only: false                      # bool
    skip_multi: false                        # bool
    allow_envfrom_empty: true                # bool
    allow_hdrfrom_mismatch: false            # bool
    allow_hdrfrom_multiple: false            # bool
    allow_username_mismatch: false           # bool
    auth_only: true                          # bool
    sign_local: true                         # bool
    try_fallback: false                      # bool
    use_domain: header                       # header | envelope
    use_esld: true                           # bool
  mx_check:
    enabled: false                           # bool
    expire: 86400                            # int 1..
  phishing:
    openphish_enabled: false                 # bool
    openphish_map:                           # text
    openphish_premium_enabled: false         # bool
    phishtank_enabled: false                 # bool
    phishtank_map:                           # text
    exclusion:                               # list: text
  rate_limit:
    whitelisted_rcpts: [postmaster, mailer-daemon] # list: text
    max_rcpt: 20                             # int 1..
    per_recipient:
      count:                                 # int 1..
      time:                                  # int 1..
      time_unit: m                           # s | m | h
    per_ip:
      count:                                 # int 1..
      time:                                  # int 1..
      time_unit: m                           # s | m | h
    per_ip_from:
      count:                                 # int 1..
      time:                                  # int 1..
      time_unit: m                           # s | m | h
    bounce:
      count:                                 # int 1..
      time:                                  # int 1..
      time_unit: m                           # s | m | h
    bounce_ip:
      count:                                 # int 1..
      time:                                  # int 1..
      time_unit: m                           # s | m | h
    user:
      count:                                 # int 1..
      time:                                  # int 1..
      time_unit: m                           # s | m | h
  spamtrap:
    enabled: false                           # bool
    fuzzy_learning: false                    # bool
    spam_learning: true                      # bool
    spam_recipients:                         # list: text
  spf:
    spf_cache_size: 2                        # int 1..
    spf_cache_expire:                        # int 1..
  av:
    force_reject: true                       # bool
    attachments_only: true                   # bool
    max_size: 20000000                       # int 1..
    whitelist:                               # list: text
  surbl:
    whitelist:                               # list: text
    exceptions:                              # list: text
  multimap:
    badfileextension: [exe, dll, scr, com, cmd, js, bat, vbs, ps1, bat, cpl, lnk, msi, msp, reg] # list: text
    whitelistsender:                         # list: text
```

## nut

Plugin: os-nut

```yaml
nut:
  enabled: false                             # bool
  mode: standalone                           # standalone | netclient
  name: UPSName                              # text
  listen: [127.0.0.1, "::1"]                 # list: text
  account:
    admin_password: Password                 # text
    mon_password: Password                   # text
  usbhid:
    enabled: false                           # bool
    args: [port=auto]                        # list: text
  apcsmart:
    enabled: false                           # bool
    args: [port=auto]                        # list: text
  apcupsd:
    enabled: false                           # bool
    hostname: localhost                      # host name
    port:                                    # port
  bcmxcpusb:
    enabled: false                           # bool
    args: [port=auto]                        # list: text
  blazerusb:
    enabled: false                           # bool
    args: [port=auto]                        # list: text
  blazerser:
    enabled: false                           # bool
    args: [port=auto]                        # list: text
  netclient:
    enabled: false                           # bool
    address:                                 # host name
    port: 3493                               # port
    user:                                    # text
    password:                                # text
  qx:
    enabled: false                           # bool
    args: [port=auto]                        # list: text
  riello:
    enabled: false                           # bool
    args: [port=auto]                        # list: text
  snmp:
    enabled: false                           # bool
    args: [community=public]                 # list: text
```

## apcupsd

Plugin: os-apcupsd

```yaml
apcupsd:
  enabled: false                             # bool
  ups_name:                                  # text
  ups_cable: smart                           # simple | smart | ether | usb | 940-0020B | 940-0020C | 940-0023A | 940-0024B | 940-0024C | 940-0024G | 940-0095A | 940-0095B | 940-0095C | 940-0119A | 940-0127A | 940-0128A | 940-0625A | 940-1524C | MAM-04-02-2000
  ups_type: apcsmart                         # apcsmart | usb | net | snmp | netsnmp | dumb | pcnet | modbus
  device:                                    # text
  polltime: 60                               # int 1..86400
  netserver: true                            # bool
  netserver_address: 127.0.0.1               # address or network
  netserver_port: 3551                       # port
  on_battery_delay: 6                        # int 0..60
  battery_level: 5                           # int -1..99
  minutes: 3                                 # int -1..60
  timeout: 0                                 # int 0..360
  annoy: 300                                 # int 10..360
  annoy_delay: 60                            # int 10..360
  kill_delay: 0                              # int 0..360
  ups_class: standalone                      # standalone | shareslave | sharemaster
  ups_mode: disable                          # disable | share
  no_logon: disable                          # disable | timeout | percent | minutes | always
```

## redis

Plugin: os-redis

```yaml
redis:
  enabled: false                             # bool
  listen:                                    # list: interface
  protected_mode: true                       # bool
  port: 6379                                 # int 1..65536
  log_level: warning                         # debug | verbose | notice | warning
  syslog_enabled: false                      # bool
  syslog_facility: LOCAL0                    # USER | LOCAL0 | LOCAL1 | LOCAL2 | LOCAL3 | LOCAL4 | LOCAL5 | LOCAL6 | LOCAL7
  databases: 16                              # int 0..
  security:
    password:                                # text
    disable_commands:                        # list: text
  limits:
    maxclients: 10000                        # int 0..
    maxmemory:                               # int 0..
    maxmemory_policy: noeviction             # noeviction | volatile-ttl | allkeys-random | volatile-random | allkeys-lru | volatile-lru
    maxmemory_samples: 5                     # int 0..
  slowlog:
    slower_than: 10000                       # int 0..
    max_len: 128                             # int 0..
```
