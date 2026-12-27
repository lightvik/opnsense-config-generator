# Разработка

## Главная идея

Имена, типы, значения по умолчанию и допустимые значения полей не описаны в коде. Генератор читает
их из тех же файлов моделей, по которым `config.xml` разбирает сама OPNsense
(`opnsense_reference/mvc_models`). Из моделей получаются и схема YAML, и XML, и
[справочник](reference.md). В коде остаётся только то, чего в моделях нет: удобные имена ключей,
проверки сочетаний полей и разделы, которые OPNsense читает старым PHP-кодом без моделей.

```text
config.yaml.j2 → template.py → yaml_loader.py → schema.py → prepare.py → references.py → checks/ → writer.py → config.xml
                 Jinja2        YAML             Pydantic    UUID, номера, имена → UUID,   сочетания   lxml
                                                            хеши паролей  проверка ссылок  полей
```

| Файл | Что делает |
|------|------------|
| `config.py` | связывает этапы, единственная точка входа для CLI и тестов |
| `template.py`, `yaml_loader.py` | Jinja2 и YAML. Значения YAML остаются текстом, повтор ключа считается ошибкой |
| `reference.py` | разбирает модели OPNsense в `ModelSpec`, `NodeSpec`, `FieldSpec` |
| `layout.py` | какая модель в каком разделе YAML, отличия имён, обязательность, подсказки для старых ключей |
| `schema.py` | строит модели Pydantic по `reference.py` и `layout.py`, превращает YAML в `Document` |
| `fields.py` | проверка одного значения по типу поля OPNsense, аналог `Base/FieldTypes/*.php` |
| `document.py` | проверенные данные: значения полей и списки записей с путями в YAML для сообщений |
| `prepare.py` | то, что иначе заполнил бы веб-интерфейс: UUID, номера, хеши, задание продления ACME |
| `references.py` | заменяет имена на UUID, `refid` или uid и сообщает о битых ссылках |
| `checks/` | правила между полями. `constraints.py` выполняет `<Constraints>` моделей, `advice.py` и `plugin_advice.py` выдают предупреждения |
| `writer.py` | `Document` → XML: точка монтирования, версия модели, булевы значения |
| `describe.py` | команда `schema` |
| `legacy_models/` | модели в формате OPNsense для разделов, у которых её нет |

## Как устроен config.xml

- **Точка монтирования** (`<mount>`) задаёт место раздела. `//OPNsense/Firewall/Filter` это
  `<OPNsense><Firewall><Filter version="…">`. Суффикс `+` (`/nat/rule+`) означает повторяющиеся
  элементы с `uuid` без общего родителя и версии.
- **Атрибут `version`** берётся из модели. Без него OPNsense считает раздел старым и запускает
  миграции, а они могут удалить записи.
- **Отсутствующий элемент и пустой элемент не одно и то же**: отсутствующий получает значение по
  умолчанию, пустой остаётся пустым. Поэтому неиспользуемые разделы не записываются вовсе.
- **Булевы значения.** В моделях это `0` и `1`. Старый PHP-код часто проверяет только наличие
  элемента, поэтому в `legacy_models/` для них есть тип `PresenceField`: ложное значение не пишется.
- **UUID** вычисляются из раздела и имени записи (`uuid5`), повторный запуск даёт тот же файл.
- **`refid` сертификатов** состоит из 13 шестнадцатеричных символов, как у `uniqid()` в PHP.

## Правила слоя `layout.py`

Имя поля переводится в `snake_case`, `descr` становится `description`, `enable` становится
`enabled`, уровень `general` исчезает, контейнер с единственным списком превращается в этот список.
Исключения перечислены в `RULES`:

```python
"Interfaces/Vip": {"vip.subnet": Rule("address", required=True)},   # другое имя
"Routing/Gateways": {"gateway_item.disabled": Rule("enabled", invert=True)},
"Unbound/Unbound": {"forwarding": MERGED, "forwarding.enabled": Rule("forwarding")},
"Cron/Cron": {"jobs.job.origin": HIDDEN},                           # не показывать
```

Там же исправлены значения по умолчанию, которые модель сама отвергает (`Rule(default=...)`), их находит
тест `test_defaults_are_valid`. Записи, на которые OPNsense ссылается через запятую из другого списка
(правила `ip_acl` в Nginx), в YAML вложены друг в друга: пары перечислены в `EMBEDDED`.

Если поле переименовано или исчезло, добавьте подсказку в `MOVED`.

## Как добавить раздел или плагин

1. Для плагина добавьте его каталог в `PLUGINS` в `scripts/sync_opnsense_reference.py`, запустите
   скрипт и добавьте каталог в `tests/opnsense/Dockerfile`.
2. Добавьте `Section(...)` в `layout.SECTIONS`, для плагина ещё имя пакета в `layout.PLUGINS`.
   Поля сразу появятся в `opnsense-config-generator schema <раздел>`.
3. Переименуйте неудобные ключи через `RULES`, скройте служебные.
4. Если тест `test_every_field_type_is_validated` нашёл новый тип поля, прочитайте его класс в
   `FieldTypes/*.php` и добавьте проверку в `fields.py` или разбор ссылки в `references.py`.
5. Прочитайте `performValidation()` модели и сделайте то же в `checks/`: OPNsense не запускает эти
   проверки при импорте файла.
6. Найдите, кто читает раздел: шаблоны `service/templates`, `plugins.inc.d/*.inc`, `src/etc/inc`.
   Поля, которые заполняет веб-интерфейс, должен заполнить `prepare.py`.
7. Добавьте пример в `docs/plugins_config.yaml.j2`, для раздела самой OPNsense в
   `docs/full_config.yaml.j2` (этого требует тест), вариант с одними обязательными полями в
   `tests/plugins_required.yaml.j2`, и обновите справочник.
8. Если настройки читает программа, которая умеет их проверять, добавьте её в
   `tests/opnsense/services.py`.

Обновить `docs/reference.md`:

```bash
sed '/^## system$/,$d' docs/reference.md > build/reference.md
opnsense-config-generator schema >> build/reference.md && mv build/reference.md docs/reference.md
```

## Проверки

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt && pip install -e .

ruff check . && ruff format --check . && mypy opnsense_config_generator scripts && pytest
```

Снимков ожидаемого XML нет намеренно: они подтверждают лишь то, что вывод не изменился. Вместо них
есть две независимые проверки.

- `tests/model_check.py` заново читает эталонные модели, без кода генератора, и сверяет с ними готовый
  XML: элемент существует, значение `OptionField` допустимо, обязательные поля заполнены, версия и
  UUID на месте. Через неё проходят все примеры из `docs`.
- `tests/opnsense` это образ Docker, в котором примеры проходят через штатные `run_migrations.php` и
  `run_validations.php` OPNsense, а созданные ею настройки служб читают сами программы:
  `named-checkconf`, `haproxy -c`, `nginx -t`, `vtysh -C` и другие из `tests/opnsense/services.py`.
  Команды указаны в начале `tests/opnsense/Dockerfile`. Туда же можно подать свой `config.xml`.

Кроме примеров из `docs` обе проверки проходит `tests/plugins_required.yaml.j2`: все плагины, у
которых заданы только обязательные поля. Он находит шаблоны, которые не справляются с пустыми.

OPNsense запускает валидацию только при сохранении из веб-интерфейса. На готовой системе её можно
выполнить вручную:

```bash
/usr/local/opnsense/mvc/script/run_migrations.php
/usr/local/opnsense/mvc/script/run_validations.php
```

Второй скрипт всегда сообщает о записях `Firewall\Alias … __<интерфейс>_network`, а при наличии групп
интерфейсов ещё о `ifgroupentry.openvpn` и подобных. Это записи самой OPNsense, а не ошибки файла.

## Обновление до новой версии OPNsense

Раз в неделю workflow `check-opnsense-release.yml` сравнивает `opnsense_reference/VERSION` с новейшим
стабильным тегом `opnsense/core` и открывает issue. Если оно ещё открыто, а вышла следующая версия,
workflow меняет заголовок и пишет комментарий.

1. Исправьте `OPNSENSE_VERSION` в `opnsense_config_generator/version.py`.
2. Запустите `python scripts/sync_opnsense_reference.py`. Он скачивает модели `opnsense/core` и
   нужных плагинов, `config.xml.sample` и собирает `options.json`: порты, протоколы, права, имена
   системных учётных записей FreeBSD, страны Wi-Fi и другие списки, которые OPNsense получает во время
   работы.
3. Просмотрите `git diff opnsense_reference`. Обратите внимание на изменившиеся `<mount>` и
   `<version>`, исчезнувшие поля и новые типы. Затем посмотрите в исходниках изменения
   `Migrations/*.php` и файлов `*.php` рядом с моделями.
4. Запустите тесты и образ из `tests/opnsense` с новой версией.
5. Обновите номер версии в README и справочник, соберите образ системы и проверьте на ней пример
   `docs/examples/carp-pair`.

Тег релиза: `opnsense-<OPNSENSE_VERSION>_v<TOOL_VERSION>`. Он запускает сборку образа Docker.
`TOOL_VERSION` должен совпадать с `version` в `pyproject.toml`, это проверяет тест.
