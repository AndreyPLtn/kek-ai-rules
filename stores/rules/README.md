# Правила агента

[Схема сборки](../../README.md#целевая-архитектура) · [Состав профилей](../recipes/README.md)

| Задача | Где менять |
| --- | --- |
| Изменить общие обязательства | [AGENTS.md](base/AGENTS.md), [импорт для Claude](base/CLAUDE.md), [команды проекта](base/Makefile) |
| Изменить порядок работы | [Короткий вариант](workflows/core.md) или [обычный вариант](workflows/standard.md) |
| Изменить правила выполнения и проверок | [Выполнение](base/execution.md), [проверка](base/verification.md), [очистка](base/verification/cleanup.md), [противоречия](base/verification/conflicts.md) |
| Изменить правила выбора | [Границы модулей](base/cohesion-coupling.md), [источники](base/sources.md), [общая навигация](router.md) |
| Добавить специальное правило | [Команда](extensions/team/), [Frontend](extensions/frontend.md), [несколько репозиториев](extensions/knowledge/) |
| Изменить поставляемые настройки клиента | [Шаблон Codex](config.toml.in), [пояснение лимита команды](team-capacity.txt) |

Сборщик помещает три корневых файла из `base/` в корень проекта, остальные правила — в `.agents/`.
Для нового обязательного файла дополни список `BASE` в [сборщике](../../tools/collection/assemble.py).
Для выборочного подключения укажи путь из `extensions/` в `rules` нужных профилей.

В `router.md` подставляются условие из `route.md` профиля и [условия навыков](../skills/routes.toml)
с учётом порядка и уточнений из [рецепта](../recipes/README.md#что-менять-в-profiletoml).
Ссылки проверяются в готовой поставке. Посмотреть результат можно в [General](../../profiles/2-agent-rules-general/.agents/README.md).
