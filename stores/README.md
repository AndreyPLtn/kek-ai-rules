# Исходники профилей

Для установки [выбери профиль](../README.md#выбор-профиля). Для изменения его состава
открой [рецепт](recipes/README.md) в `recipes/<имя>/profile.toml`. Он задаёт порядок
навыков, список ролей, вариант процесса и дополнения к правилам и документации.
Например, [рецепт General](recipes/general/profile.toml) определяет состав
[второго профиля](../profiles/2-agent-rules-general/AGENTS_README.md).

## Где изменить файл профиля

Пути слева указаны от корня готового профиля, справа — от `stores/`.

| Файл в профиле | Источник |
| --- | --- |
| `AGENTS.md`, `CLAUDE.md`, `Makefile` | Одноимённые файлы в [rules/base/](rules/base/) |
| `.agents/profile.md` | `profile.md` в папке [рецепта](recipes/README.md) |
| `.agents/README.md` | [Шаблон навигации](rules/router.md), `route.md` рецепта и [общие условия навыков](skills/routes.toml). Порядок задаёт `skills` в `profile.toml`, уточнения для одного профиля — [`route_suffix`](recipes/multi-repo/profile.toml) |
| `.agents/workflow.md` | [Короткий](rules/workflows/core.md) или [обычный](rules/workflows/standard.md) процесс по полю `workflow` |
| Другие правила в `.agents/` | [Общие правила](rules/README.md) из `rules/base/` и выбранные в рецепте дополнения из `rules/extensions/` |
| `.agents/roles/<роль>.md`, адаптеры в `.claude/agents/` и `.codex/agents/` | [Роли](roles/README.md) в `roles/<роль>/ROLE.md` |
| `skills/<навык>/` и ссылки на него в `.agents/skills/` и `.claude/skills/` | [Навыки](skills/README.md) в `skills/<навык>/SKILL.md` и материалы в `skills/<навык>/references/` |
| `.codex/config.toml` | [Шаблон Codex](rules/config.toml.in) и поля `threads`, `capacity` рецепта |
| `.agents/sources.example.toml`, выбранные при экспорте `.agents/integrations/<провайдер>/INTEGRATION.md` | [Примеры карты и инструкции провайдеров](integrations/README.md) |
| `AGENTS_README.md`, `dev_doc/README.md` | [Паспорт](docs/templates/passport.md), [карта руководств](docs/templates/index.md), данные рецепта и [дополнения](docs/fragments/) |
| `dev_doc/evals.md` | [Сценарии](evals/README.md) из `evals/matrix.toml` и `evals/blocks/` в порядке, заданном рецептом |
| Другие страницы в `dev_doc/` | [Руководства](docs/README.md) из `docs/templates/`, `docs/fragments/` и `docs/extensions/` |

## Проверка и синхронизация

Перед правкой сверь локальные изменения, затем следуй
[порядку обновления профилей](../tools/README.md#обновить-профили-в-коллекции).
