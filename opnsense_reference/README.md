# Эталонные файлы OPNsense

Копии файлов OPNsense версии, указанной в `VERSION`. Генератор читает их во время работы, тесты
сверяют с ними результат. Каталог целиком создаёт `scripts/sync_opnsense_reference.py`, вручную его не
правят. Порядок обновления описан в [docs/development.md](../docs/development.md).

| Файл | Источник |
|------|----------|
| `mvc_models/<Модуль>/<Модель>.xml` | модели из `opnsense/core` и поддерживаемых плагинов `opnsense/plugins` |
| `default_config.xml` | `src/etc/config.xml.sample` из `opnsense/core` |
| `options.json` | списки, которые OPNsense собирает во время работы: порты, протоколы, права, часовые пояса, разделы синхронизации, номера опций DHCP, имена системных учётных записей FreeBSD |

Файлы принадлежат проекту OPNsense и распространяются на условиях его лицензии (BSD 2-Clause).
