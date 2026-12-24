# Профили правил для агентов

Для обычной инженерной задачи начни с **General**. Каждый профиль можно перенести в проект
целиком, включая скрытые каталоги и символьные ссылки. Номер задаёт порядок в каталоге.

| Раздел | Когда открывать |
| --- | --- |
| [profiles/](profiles/README.md) | Выбрать готовый профиль и перенести его в проект |
| [stores/](stores/README.md) | Найти исходник файла, изменить правила или состав профиля |
| [tools/](tools/README.md) | Собрать, проверить и синхронизировать профили |
| [reference/](reference/README.md) | Сравнить состав, изучить решения и историю обновлений |

## Выбор профиля

| Профиль | Когда выбрать | Отличие |
| --- | --- | --- |
| [1 — Core](profiles/1-agent-rules-core/AGENTS_README.md) | Понятные локальные задачи | Короткий workflow, 3 навыка, работа напрямую по умолчанию |
| [2 — General](profiles/2-agent-rules-general/AGENTS_README.md) | Обычная инженерная работа | 9 общих навыков, базовый профиль для специализаций |
| [3 — Orchestration Lab](profiles/3-agent-rules-orchestration-lab/AGENTS_README.md) | Исследование управления исполнителями | 10 навыков, включая [capture-lessons](stores/skills/capture-lessons/README.md), 4 роли с экспериментальным Reviewer |
| [4 — Requirements](profiles/4-agent-rules-requirements/AGENTS_README.md) | Неоднозначное поведение и приёмка | General плюс System Analyst, 10 навыков |
| [5 — Fullstack Team](profiles/5-agent-rules-fullstack-team/AGENTS_README.md) | Координация клиента и сервера | 7 ролей, lead/leaf, интеграционные обязанности, 10 навыков |
| [6 — Frontend](profiles/6-agent-rules-frontend/AGENTS_README.md) | Веб-интерфейсы, UX/UI и производительность | Designer, 15 навыков, визуальная и браузерная проверка |
| [7 — Multi-repo](profiles/7-agent-rules-multi-repo/AGENTS_README.md) | Несколько самостоятельных репозиториев и релизов | 11 навыков, 3 роли, карта сервисов и проверка совместимости версий |

## Перенос

Открой паспорт выбранного профиля и [инструкцию по переносу](profiles/README.md#перенос-в-проект).
В существующем проекте сравни и объедини правила, настройки клиентов и Makefile.
В каждом профиле есть собственные `AGENTS.md`, навыки, роли и руководства `dev_doc/`.

## Целевая архитектура

[Рецепт](stores/recipes/README.md) задаёт состав и порядок сборки. Общие правила, роли, навыки,
подключения, документация и сценарии лежат в [каталогах исходников](stores/README.md).
Сборка работает и без готовых профилей. Для правки сначала найди
[источник нужного файла](stores/README.md#где-изменить-файл-профиля).

```mermaid
flowchart LR
    S["stores/ · исходники"] --> B["tools/collection/ · сборка и проверки"]
    B --> E["ai-build · все профили"]
    B --> A["ai-assemble · один профиль"]
    B --> D{"ai-sync · есть конфликт?"}
    D -->|Да| X["Остановка до записи"]
    D -->|Нет| P["profiles/ · готовые профили"]
    D -->|Нет| M["stores/ · состав в каталогах и манифест"]
```

## Сборка из каталогов

Для экспорта General с двумя подключениями выполни в корне коллекции следующие команды.
Нужны Make, Python 3.11+, PyYAML и поддержка символьных ссылок.

```sh
EXPORT=$(mktemp -d)
make ai-assemble PROFILE=2 OUT="$EXPORT/project" INTEGRATIONS=gitlab,jira
```

Без `INTEGRATIONS` инструкции провайдеров пропускаются. Для всех профилей используй
`make ai-build OUT="$EXPORT/all"`. Укажи новый путь вне коллекции. Изменения, сделанные
только в `profiles/`, в экспорт не попадут. Проверь их через `make ai-diff`.

## Подключение источников

[Карта проекта](profiles/2-agent-rules-general/dev_doc/sources.md) описывает, где искать задачи,
требования, код и обсуждения. Выбери [инструкции провайдеров](stores/integrations/README.md).
Учётные данные хранятся вне коллекции.

## Быстрая проверка

```sh
make ai-doctor
make ai-check
make ai-test
```

[Руководство по инструментам](tools/README.md) описывает отдельные проверки, экспорт и оценку.
Состав всех профилей можно сравнить в [матрице](reference/inventory.generated.md).

## Сопровождение коллекции

1. Выполни `make ai-audit` и проверь локальные изменения. Внеси правку в [исходники](stores/README.md).
2. Запусти `make ai-build` и проверь `make ai-diff`. При ожидаемых отличиях код выхода ненулевой.
3. Выполни `make ai-sync`. При конфликте следуй [порядку сверки](reference/sources/20-profile-build.md#если-синхронизация-остановилась).
4. Посмотри `make ai-gen-diff`. Если матрица изменилась, запусти `make ai-gen`.
   Заверши проверками `make ai-check` и `make ai-test`.

[AGENTS.md](AGENTS.md) задаёт правила работы с коллекцией. В `.agents/` находятся процедуры
[создания профиля](.agents/create-profile.md), [обновления роли](.agents/update-roles.md) и
[проверки навыка перед подключением](.agents/update-skills.md#before-importing-or-updating-an-external-skill).
История поставок ведётся в [журнале обновлений](reference/template-updates/README.md).

## Нейтральность коллекции

Сохраняй метод и проверяемые условия, используй вымышленные примеры. Перед распространением
выполни `make ai-check-neutrality` и проверь контекст вручную.
[Порядок проверки и локальный список исключаемых названий](reference/sources/11-collection-tools.md#нейтральность-материалов).
