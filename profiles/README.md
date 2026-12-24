# Готовые профили

Каждая нумерованная папка содержит один самостоятельный комплект для проекта.
[Сравни состав профилей](../reference/inventory.generated.md) или выбери паспорт по задаче.

| Задача | Профиль |
| --- | --- |
| Внести локальную правку по короткому процессу | [1 · Core](1-agent-rules-core/AGENTS_README.md) |
| Исследовать и доработать существующий проект | [2 · General](2-agent-rules-general/AGENTS_README.md) |
| Сравнить способы делегирования и ревью | [3 · Orchestration Lab](3-agent-rules-orchestration-lab/AGENTS_README.md) |
| Уточнить поведение и критерии приёмки | [4 · Requirements](4-agent-rules-requirements/AGENTS_README.md) |
| Согласовать изменения клиента и сервера | [5 · Fullstack Team](5-agent-rules-fullstack-team/AGENTS_README.md) |
| Проверить интерфейс, дизайн и производительность | [6 · Frontend](6-agent-rules-frontend/AGENTS_README.md) |
| Согласовать версии нескольких репозиториев | [7 · Multi-repo](7-agent-rules-multi-repo/AGENTS_README.md) |

## Перенос в проект

1. Выбери один профиль. Если подходят несколько, следуй [руководству по совмещению](2-agent-rules-general/dev_doc/composition.md).
2. Скопируй **содержимое его папки**, включая `.agents/`, `.claude/`, `.codex/` и относительные
   символьные ссылки. В [существующем проекте](2-agent-rules-general/dev_doc/setup.md#существующий-репозиторий)
   сначала сравни совпадающие файлы и объедини инструкции, настройки и Makefile. Сохрани README проекта.
3. Укажи команды, соглашения и владельцев проекта. Для настройки источников возьми
   [пример карты](2-agent-rules-general/.agents/sources.example.toml). В профилях 2–7 доступен
   [configure-sources](../stores/skills/configure-sources/README.md). Core читает карту напрямую.
4. Проверь ссылки, роли и доступность навыков по `dev_doc/setup.md` выбранного профиля.
   Для среды без символьных ссылок есть [вариант с полными копиями](2-agent-rules-general/dev_doc/setup.md#единственные-источники-и-переносимость).

Для работы профиля достаточно средств принимающего проекта. Утилиты коллекции, Python,
Make и Docker для переноса готовых файлов не требуются. Если нужны инструкции провайдеров,
[собери отдельный экспорт](../README.md#сборка-из-каталогов).

## Как устроен профиль

Агент начинает с `AGENTS.md`, вложенных правил и [условий выбора процедур](2-agent-rules-general/.agents/README.md).
Понятные локальные задачи он выполняет напрямую. Для архитектурных решений, архитектурной
документации, назначенных ролей, делегирования и независимой приёмки подключает
[порядок работы](2-agent-rules-general/dev_doc/workflow.md). Роль сама по себе не даёт полномочий.

Во всех профилях есть [ревью изменений](../stores/skills/review-change/README.md), включая повторное ревью.
В профилях 2–7 доступны [разбор комментариев](../stores/skills/address-review/README.md)
и [статическая проверка безопасности](../stores/skills/security-review/README.md).
Сценарии проверки находятся в `dev_doc/evals.md` внутри каждого профиля.

Для изменения коллекции найди [исходник файла](../stores/README.md) и проверь результат
[командами сборки](../tools/README.md). Сборщик создаёт нумерованные каталоги.
Этот README остаётся в коллекции.

## Переименование 2026-11-15

| Прежнее имя | Имя после переименования |
| --- | --- |
| `0-agents-info` | `0-agent-rules-reference` |
| `1-agents-rules-base` | `1-agent-rules-core` |
| `2-agents-rules-upd` | `2-agent-rules-general` |
| `3-agent-rules-orch` | `3-agent-rules-orchestration-lab` |
| `4-agents-rules-upd-with-sys-analytic` | `4-agent-rules-requirements` |
| `5-agents-rules-subagents` | `5-agent-rules-fullstack-team` |
| `6-agents-rules-front` | `6-agent-rules-frontend` |

Сейчас нумерованные профили находятся в `profiles/`, а справочник — в [reference/](../reference/README.md).
