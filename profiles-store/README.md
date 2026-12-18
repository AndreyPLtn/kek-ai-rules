# Состав профилей

[Схема сборки](../README.md#целевая-архитектура) · [Все команды и защита правок](../0-agent-rules-reference/sources/20-profile-build.md) · [Создание профиля](../.agents/create-profile.md)

В каждой папке `profile.toml` задаёт состав, `profile.md` описывает специализацию агента,
а `route.md` объясняет, когда её читать. Имя результата образуется из номера и имени папки.
Списки явные. Добавление навыка в General не меняет другие профили само по себе.

| Профиль | Состав | Специализация | Условие подключения |
| --- | --- | --- | --- |
| 1 · Core | [TOML](core/profile.toml) | [Короткий процесс](core/profile.md) | [При настройке](core/route.md) |
| 2 · General | [TOML](general/profile.toml) | [Общая инженерная работа](general/profile.md) | [При выборе профиля](general/route.md) |
| 3 · Orchestration Lab | [TOML](orchestration-lab/profile.toml) | [Исследование оркестрации](orchestration-lab/profile.md) | [Для эксперимента](orchestration-lab/route.md) |
| 4 · Requirements | [TOML](requirements/profile.toml) | [Требования](requirements/profile.md) | [При неоднозначности](requirements/route.md) |
| 5 · Fullstack Team | [TOML](fullstack-team/profile.toml) | [Работа команды](fullstack-team/profile.md) | [При разделении работы](fullstack-team/route.md) |
| 6 · Frontend | [TOML](frontend/profile.toml) | [Интерфейс](frontend/profile.md) | [Для UI](frontend/route.md) |
| 7 · Multi-repo | [TOML](multi-repo/profile.toml) | [Независимые репозитории](multi-repo/profile.md) | [При переходе границ](multi-repo/route.md) |

## Что менять в profile.toml

| Поля | Как используются |
| --- | --- |
| `number`, `title`, `purpose`, `difference` | Номер каталога и паспорт профиля. Число ролей и навыков вычисляет сборщик |
| `threads`, `capacity` | Лимит Codex и необязательная поясняющая заметка `team` |
| `workflow` | Вариант `core` или `standard` для процесса и руководства по источникам |
| `roles`, `skills` | Имена каталогов ролей и навыков. Порядок навыков задаёт порядок в таблице маршрутов |
| `rules`, `docs` | Пути внутри `rules-store/extensions/` и `docs-store/extensions/`. Получатели — `.agents/` и `dev_doc/` |
| `matrix`, `evals` | Группы строк и блоки [сценариев](../evals-store/README.md) в порядке сборки |
| `[fragments]` | Имена дополнений к [документации](../docs-store/README.md) без расширения |
| `[route_suffix]` | Уточнение общего условия. В Multi-repo обычное исследование ограничено одним проектом |

Для примера сравни [состав Frontend](frontend/profile.toml) с [его паспортом](../6-agent-rules-frontend/AGENTS_README.md).
Пути в Markdown специализаций рассчитаны на собранные файлы внутри проекта.

После правки проверь `make ai-build` и `make ai-diff`. Команда `make ai-sync` обновит поставки,
колонки профилей в каталогах ролей и навыков и [снимок последней синхронизации](manifest.json).
Снимок помогает обнаружить локальную правку перед заменой. Он содержит SHA-256 обычных файлов,
цели ссылок и значения генерируемых колонок. Редактировать снимок вручную опасно.
