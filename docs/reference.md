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
    ipaddr:                                  # address/prefix | dhcp | pppoe | ppp | pptp | l2tp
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
    ipaddrv6:                                # address/prefix | dhcp6 | linklocal | slaac | 6rd | 6to4 | idassoc6 | track6 | pppoev6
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
    type: alert                              # host | network | port | url | urltable | urljson | geoip | networkgroup | mac | asn | dynipv6host | authgroup | internal | external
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
      transport: udp                         # udp4 | tcp4 | udp6 | tcp6 | tls4 | tls6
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
