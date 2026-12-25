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
Укажи новый путь вне коллекции в существующей папке. Без `OUT` команда `make ai-build` проверит
временную сборку и удалит её. [Сборщик](collection/assemble.py) читает [исходники](../stores/README.md).
Правки только в `profiles/` в экспорт не попадут. Без `INTEGRATIONS` инструкции провайдеров пропускаются.

## Обновить профили в коллекции

1. Перед правкой проверь `git status --short` и `make ai-audit`. Сохрани местные изменения
   и найди [источник нужного файла](../stores/README.md#где-изменить-файл-профиля).
2. После правки исходника запусти `make ai-build`, затем изучи `make ai-diff`. Каждый профиль
   сравнивается с чистой сборкой по собственному рецепту. При расхождениях код выхода
   ненулевой. Сверь изменения файлов, ссылок, колонок каталогов и снимка.
3. Для ожидаемых изменений выполни `make ai-sync`. [Сверка](collection/reconcile.py)
   учитывает [предыдущий снимок](../stores/recipes/manifest.json). При конфликте запись
   остановится. [Согласуй изменения](../reference/sources/20-profile-build.md#если-синхронизация-остановилась)
   и повтори сверку. Команда обновляет профили, колонки каталогов ролей и навыков и снимок.
   Устаревшие файлы остаются на месте до отдельного решения об удалении.
4. Посмотри `make ai-gen-diff`. Если изменился состав или указатель рецептов,
   обнови [матрицу](../reference/inventory.generated.md) командой `make ai-gen`.
   Перед записью она сверит профили с чистой сборкой. При расхождении вернись к шагу 2.
5. Запусти `make ai-check`. Для изменений инструментов выполни также `make ai-test`.

Для [проверки текущей матрицы](../reference/inventory.generated.md) без записи используй
`make ai-gen-check`. Историю изменений правил и проверок см. в [справочнике](../reference/README.md).

## Выбрать проверки поведения

```sh
make ai-eval-plan CHANGED=stores/skills/address-review/SKILL.md
make ai-eval-check
make ai-routing PROFILE=2
```

[Оценщик](collection/evaluate.py) подбирает сценарии и проверяет эталоны и контрпримеры.
[План маршрутизации](collection/routing.py) выводит задания без ответов. Для измерения
поведения клиента подготовь [отдельную копию и журнал прогона](../reference/sources/17-routing-and-outcomes.md).

Для `evaluate.py prepare` передай в `--root` корень коллекции или полный экспорт с нумерованными
каталогами. Имя каталога экспорта произвольное. В `--work` укажи новый путь за пределами
коллекции и выбранного экспорта. Например, после [полной сборки](#собрать-копию-вне-репозитория)
подготовь задание для General.

```sh
python3 -B tools/collection/evaluate.py prepare --root "$EXPORT/all" --profile 2 --case research --work "$EXPORT/work"
```

Для испытаний с кодом есть
[локальные задачи](../reference/sources/18-conditional-workflow.md)
и [примеры ревью с историей Git](../reference/sources/19-code-review.md).

Для сравнения инструментов используй [пассивный эксперимент](../reference/sources/27-passive-experiments.md).
[Подготовка и завершение попытки](collection/experiment.py) поддерживают задачи с рабочей копией.
Сверить подключение на искусственных журналах можно через `make ai-experiment-check ANALYZER="$ANALYZER"`.
В `ANALYZER` укажи путь к локальной программе измерений. Для штатных проверок коллекции она не нужна.

## Где менять инструменты

Пути коллекции описаны в [paths.py](collection/paths.py), чтение рецептов — в
[recipes.py](collection/recipes.py), проверка состава — в [catalog.py](collection/catalog.py).
[check.py](collection/check.py) связывает проверки и формирует матрицу. См. также
[тесты сборки и проверок](collection/tests/) и
[историю изменений сборки и сверки](../reference/sources/24-collection-maintenance.md).
