# Инструменты коллекции

Запускай `make` из [корня коллекции](../README.md). Понадобятся Python 3.11+, PyYAML,
Make, Git и поддержка символьных ссылок. Проверки коллекции работают без сети и без запуска
клиентов. Для [переноса готового профиля](../profiles/README.md) эти утилиты не нужны.

| Каталог | Для чего нужен |
| --- | --- |
| [collection/](collection/) | Сборка профилей, сверка изменений, генерация матрицы и оценка сценариев |
| [neutrality/](neutrality/) | Проверка путей, содержимого и целей ссылок перед распространением |
| [gitlab-review/](gitlab-review/README.md) | Сводка входящих замечаний GitLab и работа с локальным снимком обсуждений |
| [lab/](lab/usage.py) | Сравнение двух недель по агрегированным счётчикам из выбранной локальной базы Codex |

## Проверить состояние

```sh
make ai-doctor
make ai-audit
make ai-check
make ai-test
```

`ai-audit` сравнивает [профили](../profiles/README.md) с чистой сборкой и показывает
повторы. `ai-check` проверяет нейтральность, состав, ссылки, маршруты, матрицу, автономность
копий и контрольные ответы. `ai-test` запускает тесты инструментов во временных каталогах.

| Задача | Команда |
| --- | --- |
| Сверить роли и адаптеры или навыки и их маршруты | `make ai-check-roles` или `make ai-check-skills` |
| Проверить Markdown и переносимость | `make ai-check-links` и `make ai-check-portability` |
| Проверить весь репозиторий или только исходники | `make ai-check-neutrality` или `make ai-check-stores` |
| Получить состав профилей | `make ai-inventory` или `make -s ai-inventory JSON=1` |
| Проверить пример карты проекта | `make ai-sources-check SOURCES=profiles/2-agent-rules-general/.agents/sources.example.toml` |

Для проверки нейтральности можно подключить [внешний локальный список](../reference/sources/11-collection-tools.md#нейтральность-материалов).
Команды `ai-sources*` используют [утилиту карты проекта](../stores/skills/configure-sources/scripts/sources.py).
Отдельная команда `ai-sources-probe` проверяет чтение указанного ресурса.

## Собрать копию вне репозитория

```sh
EXPORT=$(mktemp -d)
make ai-build OUT="$EXPORT/all"
make ai-assemble PROFILE=2 OUT="$EXPORT/general"
make ai-assemble PROFILE=2 OUT="$EXPORT/connected" INTEGRATIONS=gitlab,jira
```

В `all/` появятся нумерованные каталоги. В `general/` окажется содержимое одного
профиля, в `connected/` к нему добавятся две [инструкции провайдеров](../stores/integrations/README.md).
Для каждого запуска нужен новый путь. Без `OUT` команда `make ai-build` проверит временную
сборку и удалит её. [Сборщик](collection/assemble.py) читает [исходники](../stores/README.md).

## Обновить профили в коллекции

1. После правки исходников выполни `make ai-build` и проверь `make ai-diff`.
   Расхождения дают ненулевой код выхода. При неожиданном отличии [разбери конфликт](../reference/sources/20-profile-build.md#если-синхронизация-остановилась).
2. Если изменения ожидаемы, запусти `make ai-sync`. [Сверка](collection/reconcile.py) учитывает
   [предыдущий снимок](../stores/recipes/manifest.json) и останавливает запись при конфликте.
   Команда обновляет нумерованные профили, колонки каталогов ролей и навыков и сам снимок.
3. Проверь `make ai-gen-diff`. Если [матрица](../reference/inventory.generated.md) изменилась,
   обнови её через `make ai-gen`. Повтори `make ai-check` и `make ai-test`.

## Выбрать проверки поведения

```sh
make ai-eval-plan CHANGED=stores/skills/address-review/SKILL.md
make ai-eval-check
make ai-routing PROFILE=2
```

[Оценщик](collection/evaluate.py) подбирает сценарии и проверяет эталоны и контрпримеры.
[План маршрутизации](collection/routing.py) выводит задания без ответов. Для измерения
поведения клиента подготовь [отдельную копию и журнал прогона](../reference/sources/17-routing-and-outcomes.md).
Оценщик принимает в `--root` как корень коллекции с папкой `profiles/`, так и полный экспорт
с нумерованными каталогами прямо в `"$EXPORT/all"`. Для испытаний с кодом есть [локальные задачи](../reference/sources/18-conditional-workflow.md)
и [примеры ревью с историей Git](../reference/sources/19-code-review.md).

## Где менять инструменты

Пути коллекции описаны в [paths.py](collection/paths.py), чтение рецептов — в
[recipes.py](collection/recipes.py), проверка состава — в [catalog.py](collection/catalog.py).
[check.py](collection/check.py) связывает проверки и формирует матрицу. См. также
[тесты сборки и проверок](collection/tests/), [справочник команд](../reference/sources/11-collection-tools.md)
и [порядок сборки и синхронизации](../reference/sources/20-profile-build.md).
