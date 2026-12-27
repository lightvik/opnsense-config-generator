<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="logo-dark.svg">
    <img src="logo-light.svg" alt="logo" width="660">
  </picture>
</div>

## Описание

Генерирует `config.xml` для OPNsense из одного файла YAML с шаблонами Jinja2. Готовый файл
импортируется в систему или кладётся в образ, настраивать её через веб-интерфейс не нужно.

Целевая версия: **OPNsense 26.7.11**. Формат и проверки построены на моделях самой OPNsense этой
версии, поэтому ошибки видны до импорта, а не после:

```text
$ opnsense-config-generator render
3 error(s), config.xml was not written:
  system.webgui.ssl_certref: unknown certificate 'Web'; none are defined
  filter.rules[0].source.network: 'internal_network' is no address, network, interface or alias; did you mean 'internal_networks'?
  filter.rules[1].interface: unknown interface 'opt5'; expected one of: lan, wan
```

## Быстрый старт

```bash
curl -O https://raw.githubusercontent.com/lightvik/opnsense-config-generator/master/docs/minimal_config.yaml.j2
mv minimal_config.yaml.j2 config.yaml.j2         # поправьте под свою сеть
export ROOT_PASSWORD='...'                       # пароль пользователя root

docker run --rm --volume "$(pwd):/work" --env ROOT_PASSWORD \
  ghcr.io/lightvik/opnsense-config-generator:latest
```

Результат: `build/config.xml`. Импорт: **System → Configuration → Backups → Restore**.

Чтобы получить готовый образ виртуальной машины, передайте файл в
[packer-opnsense](https://github.com/lightvik/packer-opnsense): он установит OPNsense в `qcow2` через
QEMU/KVM.

## Использование

```text
config.yaml.j2 → Jinja2 → build/config.yaml → проверка → build/config.xml
```

### Docker

Рабочий каталог контейнера: `/work`. Файлы создаются от имени `root`, если не добавить
`--user "$(id -u):$(id -g)"`.

```bash
docker run --rm --volume "$(pwd):/work" ghcr.io/lightvik/opnsense-config-generator:latest render \
  --template config.yaml.j2 \
  --intermediate build/config.yaml \
  --output build/config.xml
```

### Локально

Нужен **Python 3.12+**.

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
pip install -e .

opnsense-config-generator render
```

### Команды

| Команда | Описание |
|---------|----------|
| `render` | создать `config.xml` |
| `schema [раздел]` | показать все ключи раздела, их типы и значения по умолчанию |

| Параметр `render` | По умолчанию        | Описание                         |
|-------------------|---------------------|----------------------------------|
| `--template`      | `config.yaml.j2`    | шаблон Jinja2                    |
| `--intermediate`  | `build/config.yaml` | готовый YAML, удобен для отладки |
| `--output`        | `build/config.xml`  | итоговый `config.xml`            |

Код возврата 1 означает ошибку, `config.xml` при этом не меняется. Проверка идёт этапами: сначала
ключи и значения, затем ссылки, затем сочетания параметров, поэтому после исправления могут найтись
следующие ошибки. Предупреждения (`warning:`) сообщают о настройках, которые OPNsense примет, но они
не подействуют или потребуют внимания.

**Оба файла в `build/` содержат хеши паролей, закрытые ключи и общие секреты.** Они создаются с
правами 0600, не храните их в git.

## Шаблон

| Файл | Что в нём |
|------|-----------|
| [`docs/minimal_config.yaml.j2`](docs/minimal_config.yaml.j2) | заготовка: WAN, LAN, DHCP, DNS |
| [`docs/full_config.yaml.j2`](docs/full_config.yaml.j2) | сама система и частые плагины: все разделы с пояснениями |
| [`docs/plugins_config.yaml.j2`](docs/plugins_config.yaml.j2) | остальные плагины, каждый со своим примером |
| [`docs/examples/carp-pair`](docs/examples/carp-pair/README.md) | пара с CARP, BIND, OpenVPN и синхронизацией |
| [`docs/reference.md`](docs/reference.md) | все ключи с типами и значениями по умолчанию |
| [`docs/migration.md`](docs/migration.md) | переход с версии 1.x |

### Возможности Jinja2

```yaml
# Переменные окружения
hostname: {{ env.get('MY_HOSTNAME', 'fw') }}

# Секреты из отдельного файла
{% set secrets = load_yaml('secrets.yaml') %}
password: "{{ secrets.root_password_hash }}"

# Многострочные значения: ключи и сертификаты
prv: {{ secrets.server_key | tojson }}
```

Обращение к несуществующей переменной или ключу даёт ошибку, а не пустую строку. Файлы ищутся
относительно текущего каталога. Все секреты для примеров создаёт `docs/make-secrets.sh`.

### Формат YAML

- **Ключи** называются как поля OPNsense в `snake_case`. Неизвестный ключ считается ошибкой.
- **Ссылки пишутся по имени**: интерфейс (`lan`), алиас, шлюз, сертификат, категория, канал шейпера,
  пользователь. UUID и `refid` генератор подставляет сам и сообщает, если записи с таким именем нет.
- **Незаданное** получает значение по умолчанию OPNsense. Пустое значение (`key:`) равно незаданному.
- **Списки** можно писать одним значением: `interface: lan` вместо `interface: [lan]`.
- **Адрес с префиксом** пишется слитно: `ipaddr: 192.0.2.1/24`.
- **Источник и назначение** в правилах: `source: lan` или
  `destination: {network: 192.0.2.5, port: https, invert: false}`.
- **Порядок правил** в файле сохраняется, `sequence` нужен, только чтобы его изменить.
- **Повторный запуск** с теми же данными даёт тот же файл байт в байт.

### Значения по умолчанию, о которых стоит знать

- **Консоль требует входа.** OPNsense без параметра `disableconsolemenu` открывает на консоли меню с
  правами `root` без пароля. Генератор включает этот параметр, если явно не указать
  `system.disableconsolemenu: false`.
- **SSH выключен**, а после `ssh.enabled: true` принимает только ключи и не пускает `root`.
  Пользователю для входа нужны `authorized_keys`, `shell` и группа с правом `page-all`. Пользователь
  без `password` по паролю войти не может.
- **Имена системных учётных записей FreeBSD** (`operator`, `www`, `bind` и другие) запрещены:
  OPNsense не смогла бы создать такого пользователя.
- **Плагины импорт не устанавливает.** `system.firmware.plugins` только записывает их список. Поставьте
  пакеты при сборке образа или на готовой системе: **System → Firmware → Plugins** покажет
  недостающие и предложит установить их.
- **Списки блокировки DNS** (Unbound, BIND, dnscrypt-proxy) OPNsense скачивает только по заданию
  `cron`, генератор предупредит, если его нет.
- **dnscrypt-proxy при первом запуске нужен интернет**: он скачивает списки серверов. Без них служба
  завершается, и внешние имена не разрешаются, если DNS идёт через неё. Когда связь появится,
  запустите её: **System → Diagnostics → Services**.
- **Некоторым плагинам после импорта нужно действие**, генератор напомнит о нём. ZeroTier подключается к
  сети командой `configctl zerotier join <сеть>`, NetBird кнопкой **Connect** в веб-интерфейсе, ClamAV
  запускается после первой загрузки баз: `configctl clamav start`.
- **HAProxy, который уже работал до импорта,** продолжит со старыми настройками, пока не нажать
  **Apply** в его разделе. На новой системе он запускается сам.
- **Wi-Fi**: одна запись `wireless` это одна сеть адаптера. В `interfaces` указывается её `cloneif`,
  например `ath0_wlan1`, а не сам адаптер. Канал, страну и мощность OPNsense берёт из записи с
  `use_common: true`, она нужна ровно одна на адаптер. WPA3 в OPNsense нет. На настоящей карте раздел
  не проверялся.

## Поддерживаемые разделы

| Раздел | Описание |
|--------|----------|
| **Система** | |
| `system` | имя узла, DNS, консоль, веб-интерфейс, SSH, пользователи, группы, серверы входа (RADIUS, LDAP, TOTP), пакеты |
| `tunables` | параметры ядра (`sysctl`) |
| `certs` | центры сертификации, сертификаты, списки отзыва |
| `cron`, `syslog`, `monit` | задания, удалённый журнал, наблюдение за службами |
| `netflow`, `system_health`, `hostwatch` | сбор статистики и обнаружение узлов |
| **Сеть** | |
| `interfaces`, `interface_groups`, `interface_settings` | назначение и адреса интерфейсов |
| `vlans`, `laggs`, `bridges`, `ppps`, `wireless` | VLAN и QinQ, LACP, мосты, PPPoE, Wi-Fi |
| `gifs`, `gres`, `vxlans`, `loopbacks`, `taps` | туннели и виртуальные устройства |
| `virtualip`, `hasync` | CARP, дополнительные адреса, синхронизация пары |
| `gateways`, `gateway_groups`, `staticroutes` | шлюзы, резервирование каналов, маршруты |
| `neighbors`, `radvd` | статические записи ARP/NDP, объявления маршрутизатора |
| **Межсетевой экран** | |
| `filter`, `nat` | правила, исходящий NAT, порт-форвард, 1:1, NPTv6 |
| `aliases`, `geoip`, `categories`, `schedules` | алиасы, GeoIP, метки, расписания |
| `trafficshaper` | ограничение скорости |
| **Службы** | |
| `unbound`, `dnsmasq` | DNS |
| `kea`, `dhcrelay` | DHCP |
| `ntpd` | время |
| `openvpn`, `ipsec`, `wireguard` | VPN |
| **Плагины: прокси и веб** | |
| `haproxy`, `caddy`, `nginx` | обратные прокси (`os-haproxy`, `os-caddy`, `os-nginx`) |
| `squid`, `c_icap` | прокси для клиентов и его проверка на вирусы (`os-squid`, `os-c-icap`) |
| `relayd`, `stunnel` | балансировка (`os-relayd`), TLS для чужих служб (`os-stunnel`) |
| `acme_client` | сертификаты Let's Encrypt (`os-acme-client`) |
| **Плагины: сеть** | |
| `frr` | BGP, OSPF, RIP, BFD, статические маршруты (`os-frr`) |
| `isc_dhcp` | DHCP и DHCPv6 от ISC (`os-isc-dhcp`) |
| `upnp`, `mdns_repeater`, `igmp_proxy` | UPnP и NAT-PMP, mDNS, IGMP (`os-upnp`, `os-mdns-repeater`, `os-igmp-proxy`) |
| `tayga` | NAT64 (`os-tayga`) |
| `ddclient`, `rfc2136` | динамический DNS (`os-ddclient`, `os-rfc2136`) |
| `bind`, `dnscrypt_proxy` | DNS (`os-bind`, `os-dnscrypt-proxy`) |
| `chrony` | время (`os-chrony`) |
| **Плагины: VPN и вход** | |
| `tailscale`, `zerotier`, `netbird` | готовые частные сети (`os-tailscale`, `os-zerotier`, `os-netbird`) |
| `tinc`, `openconnect`, `cloudflared` | Tinc, клиент OpenConnect, туннель Cloudflare (`os-tinc`, `os-openconnect`, `os-cloudflared`) |
| `freeradius` | сервер RADIUS (`os-freeradius`) |
| **Плагины: безопасность** | |
| `crowdsec`, `maltrail`, `wazuh_agent` | обнаружение атак (`os-crowdsec`, `os-maltrail`, `os-wazuh-agent`) |
| `clamav`, `tor` | антивирус (`os-clamav`), Tor (`os-tor`) |
| **Плагины: наблюдение** | |
| `telegraf`, `node_exporter`, `netdata`, `ntopng` | сбор метрик (`os-telegraf`, `os-node_exporter`, `os-netdata`, `os-ntopng`) |
| `zabbix_agent`, `zabbix_proxy` | Zabbix (`os-zabbix8-agent`, `os-zabbix8-proxy` и прежние версии `74`, `7`, `6`) |
| `net_snmp`, `lldpd` | SNMP (`os-net-snmp`), LLDP (`os-lldpd`) |
| **Плагины: почта, питание, прочее** | |
| `postfix`, `rspamd`, `redis` | почтовый шлюз, антиспам и его хранилище (`os-postfix`, `os-rspamd`, `os-redis`) |
| `nut`, `apcupsd` | источники бесперебойного питания (`os-nut`, `os-apcupsd`) |
| `git_backup`, `nextcloud_backup`, `sftp_backup` | копия настроек (`os-git-backup`, `os-nextcloud-backup`, `os-sftp-backup`) |
| `qemu_guest_agent` | агент QEMU (`os-qemu-guest-agent`) |

### Что не проверено

Примеры из `docs` загружались на OPNsense 26.7.11 в виртуальной машине: службы запускаются и принимают
созданные настройки. С настоящими клиентами и внешними системами проверено не всё:

| Раздел | Что не проверено |
|--------|------------------|
| `cloudflared`, `openconnect`, `nut` | запуск службы: нужны токен, сервер и источник бесперебойного питания |
| `apcupsd` | связь с источником бесперебойного питания |
| `tailscale`, `zerotier`, `netbird`, `tinc` | подключение к настоящей сети |
| `frr` | обмен маршрутами с соседями |
| `isc_dhcp`, `upnp`, `mdns_repeater`, `igmp_proxy`, `tayga`, `freeradius` | работа с клиентами |
| `ddclient`, `rfc2136` | обновление адреса в DNS |
| `git_backup`, `nextcloud_backup`, `sftp_backup` | отправка копии |
| `postfix`, `rspamd` | доставка и проверка писем |
| `telegraf`, `wazuh_agent`, `zabbix_agent`, `zabbix_proxy` | обмен с сервером |
| `acme_client` | настоящий Let's Encrypt, проверен только тестовый центр сертификации |
| `chrony` | синхронизация с серверами времени |
| `wireless` | настоящая карта Wi-Fi, проверены только созданные файлы настроек |

### Что не поддерживается

- **Копии настроек по почте** (`os-mail-backup`): пакета нет в репозитории OPNsense 26.7, а
  установленный вручную плагин останавливает на ней планировщик `cron`.
- **Плагины, которых нет в таблице разделов**, среди них `os-OPNProxy`, `os-web-proxy-sso`,
  `os-ndp-proxy-go`, `os-udpbroadcastrelay`, `os-siproxd`, `os-turnserver`, `os-radsecproxy`,
  `os-collectd`, `os-beats`, `os-smart` и `os-gdrive-backup`.

Импорт `config.xml` заменяет всю конфигурацию. Настройки неподдерживаемых плагинов сохраните заранее и
верните вручную.

## Версии

Тег релиза содержит обе версии: `opnsense-<версия OPNsense>_v<версия инструмента>`, например
`opnsense-26.7.11_v2.1.0`. Для другой версии OPNsense берите образ Docker с её тегом: разделы и поля
меняются даже между исправительными выпусками.

## Разработка

Устройство кода, проверки и обновление до новой версии OPNsense описаны в
[docs/development.md](docs/development.md).
