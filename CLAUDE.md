# CLAUDE.md — opnsense-config-generator

Генератор `config.xml` для OPNsense: Jinja2 → YAML → Pydantic → lxml. Перед изменениями прочитай
[docs/development.md](docs/development.md): устройство кода, формат `config.xml`, как добавить раздел,
как обновиться до новой версии OPNsense.

## Правила

- Источник истины: модели в `opnsense_reference/` и исходники OPNsense того же тега, а не прежний
  вывод генератора. Имена, типы и значения из моделей в код не копируются.
- `opnsense_reference/` меняет только `scripts/sync_opnsense_reference.py`.
- Каждая проверка в `checks/` повторяет поведение OPNsense. Прежде чем добавить её, найди место в
  исходниках, где оно задано.
- `docs/reference.md` создаётся командой `schema`, вручную его не правят.
- В репозитории только документационные адреса (RFC 5737, RFC 3849) и домены `example.com`. Никаких
  секретов, в том числе значений по умолчанию. Конфигурации пользователей закрыты `.gitignore`.

## Команды

```bash
.venv/bin/ruff check . && .venv/bin/ruff format --check .
.venv/bin/mypy opnsense_config_generator scripts
.venv/bin/pytest
.venv/bin/opnsense-config-generator schema <раздел>
```
