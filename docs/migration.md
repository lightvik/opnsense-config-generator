# Переход с версии 1.x на 2.0

Версия 2.0 рассчитана на OPNsense 26.7.11 и строит формат YAML по её моделям. Старые шаблоны нужно
поправить. Генератор сам находит всё, что изменилось: на каждый старый ключ он выводит ошибку с
подсказкой, например `system.dnsserver: unknown key, renamed to 'dns_servers', a list`.

**Чтобы остаться на 1.x**, замените `latest` на последний образ этой ветки. Он рассчитан на OPNsense
26.1.6: `ghcr.io/lightvik/opnsense-config-generator:opnsense-26.1.6_v1.1.6`.

Порядок действий:

1. Запустите `opnsense-config-generator render` на старом шаблоне и исправляйте ошибки по списку.
   Все ошибки одного этапа выводятся сразу; после исправления ключей могут появиться ошибки в
   значениях, затем в ссылках и сочетаниях параметров.
2. Просмотрите раздел [«Что изменилось без ошибок»](#что-изменилось-без-ошибок).
3. Сравните готовый `config.xml` с тем, что сейчас работает: **System → Configuration → Backups**.
   Версия 1.x писала часть разделов в формате, который OPNsense молча отбрасывала, поэтому правила
   и алиасы, которых раньше не было в системе, теперь появятся.

## Переименованные и перенесённые ключи

| Раздел | 1.x | 2.0 |
|--------|-----|-----|
| все | лишний уровень: `interfaces.interfaces`, `vlans.vlans`, `laggs.laggs`, `bridges.bridges`, `gateways.gateways`, `aliases.aliases`, `staticroutes.routes`, `cron.jobs`, `radvd.entries` | записи сразу внутри раздела |
| все | `syslog.general`, `monit.general`, `bind.general`, `chrony.general`, `acme_client.settings` | ключи сразу внутри раздела |
| все | `disabled: true` | `enabled: false` |
| `system` | `dnsserver`, `dns1gw` … `dns8gw` | `dns_servers: [{address: …, gateway: …}]` |
| `system` | `timeservers` | `ntpd.servers` |
| `system` | `ipv6allow` | `interface_settings.disableipv6` |
| `system` | `users[].groupname` | `groups[].members` |
| `system` | `users[].scope`, `groups[].scope` | заполняется само |
| `system` | `rrdbackup`, `netflowbackup`, `webgui.loginautocomplete` | в OPNsense больше нет |
| `system` | `ssh.group` | OPNsense его не читает, вход по SSH даёт группа с правом `page-all` |
| `interfaces` | `if_name` | `if` |
| `interfaces` | `vlanif` | имя VLAN указывается в `if` |
| `interfaces` | `wireless` | раздел `wireless` |
| `gateways` | `default_gw_switch_default` | `system.gw_switch_default` |
| `bridges` | `stp: true`, `rstp: true` | `enablestp: true` и `proto: stp` или `rstp` |
| `laggs` | `laggport` | `members` |
| `filter` | `rules[].type` | `rules[].action` |
| `filter`, `nat` | `source: {address: …}` | `source: {network: …}` или просто `source: …` |
| `filter` | `rules[].floating` | правило без `interface` или с несколькими уже плавающее |
| `filter` | `rules[].associated_rule_id` | `nat.port_forwards[].pass` |
| `filter` | `rules[].tracker` | `rules[].uuid`, обычно не нужен |
| `nat` | `outbound_rules[]`: `targetip`, `targetip_subnet`, `natport`, `sourceport`, `dstport` | `target`, `target_port`, `source.port`, `destination.port` |
| `nat` | `port_forwards[]`: `associated_rule_id`, `pass_rule` | `pass: rule` или `pass: pass` |
| `nat` | `one_to_one[].target` | `one_to_one[].external` |
| `nat` | `category` | `categories` |
| `unbound` | `hosts[].host`, `hosts[].ip` | `hosts[].hostname`, `hosts[].server` |
| `unbound` | `hosts[].alias` | `aliases[]` со ссылкой на запись `hosts` |
| `unbound` | `domainoverrides`, `forward_servers` | `dots[]` с `type: forward` |
| `unbound` | `forward_tls_upstream` | `dots[]` с `type: dot` |
| `unbound` | кеш, журнал, `prefetch`, `privateaddress` и другие тонкие настройки | `advanced.*` |
| `dnsmasq` | `hosts[].mac`, `dhcp_options[].number` | `hosts[].hwaddr`, `dhcp_options[].option` или `option6` |
| `trafficshaper` | `rules[]`: `target_pipe`, `target_queue` | `rules[].target` с описанием канала или очереди |
| `wireguard` | `description` | `name` |
| `acme_client` | `validations[].dns_credentials`, `actions[].extra_params` | ключи выбранного `dns_service` или `type` |

## Стало обязательным или запрещённым

| Что | Почему |
|-----|--------|
| `system.users` с пользователем `root` | без него в систему не войти |
| имена и номера пользователей и групп, занятые в FreeBSD (`operator`, `www`, `bind` и другие) | OPNsense не может создать такую учётную запись, вход не работает |
| `bind.rndcsecret` | в 1.x был зашит один общеизвестный ключ. Новый: `openssl rand -base64 32` |
| `serial` и запись NS у первичных зон BIND | без них BIND не загружает зону |
| `interface` и `destination` у порт-форвардов, `interface` у 1:1, NPT и шейпера | молчаливое значение по умолчанию транслировало бы не ту сторону |
| `vlanif` у VLAN: `vlan01`, `vlan0.10` или прежний вид `vtnet1_vlan10` | другие имена OPNsense не принимает |
| в описаниях интерфейсов только латиница, цифры и `_` | то же |
| шлюз маршрута и интерфейса: имя, а не IP | OPNsense ищет шлюз по имени |

## Что изменилось без ошибок

- **Консоль требует входа.** 1.x не писала `disableconsolemenu`, и OPNsense открывала на консоли меню с
  правами `root` без пароля. Теперь вход требуется, прежнее поведение включает
  `system.disableconsolemenu: false`.
- **`system.ssh.passwordauth: true` теперь действует**: вход по паролю включается. 1.x этот ключ
  принимала, но в `config.xml` не записывала. Без него SSH, как и раньше, принимает только ключи.
- **UUID записей другие.** Если на них ссылается внешняя автоматизация, задайте `uuid` явно.
- **Соль хеша пароля постоянна** для пары «пользователь и узел», поэтому повторный запуск даёт тот же
  файл. Готовый хеш вместо пароля принимается как раньше.
- **Значения YAML остаются текстом**: `country: NO`, `mac: 00:11:22:33:44:55` и `version: 1.10` больше
  не превращаются в `false`, число и `1.1`.
- **`build/config.yaml` и `build/config.xml` доступны только владельцу** (0600), внутри хеши и ключи.
