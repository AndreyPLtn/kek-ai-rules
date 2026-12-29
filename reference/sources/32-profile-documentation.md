# Документация профилей после переименования

29 декабря 2026 года. В [ноябрьском обновлении](../template-updates/2026-11-29-dev-doc.md)
разработчикам отвели отдельный каталог `dev_doc/`. Сохраняется разделение задач человека
и агента. Для человека теперь есть привычные `README.md` и `docs/`. Агент по-прежнему
начинает с `AGENTS.md` и выбирает процедуры в `.agents/README.md`.

В [каталоге профилей](../../README.md#выбор-профиля) каждая ссылка открывает обзор и
быстрый старт. У [сборщика](../../tools/collection/assemble.py) остались отдельные
[шаблоны обзора и оглавления](../../stores/docs/README.md). Одно руководство можно
открыть прямо из общего оглавления. Для нескольких страниц по одной теме есть короткий
указатель, например [Оркестрация](../../profiles/3-agent-rules-orchestration-lab/docs/orchestration/README.md).

Схема показывает новый путь читателя. [Проверка ссылок](../../tools/collection/check.py)
проходит по страницам внутри `docs/`. Ссылка только из инструкций агента не заменяет оглавление.

```mermaid
flowchart LR
    A["Открыть README профиля"] --> B["Перейти в оглавление docs"]
    B --> C{"У темы несколько страниц?"}
    C -->|Да| D["Выбрать страницу в оглавлении темы"]
    C -->|Нет| E["Открыть руководство"]
    D --> E
```

## Как найти страницу из прежней публикации

Статьи 01–31 и записи по 28 декабря включительно сохраняют прежние адреса.
Прямые ссылки с этими адресами в текущей версии коллекции не открываются.
Выбери профиль в таблице или замени `AGENTS_README.md` на `README.md`, а `dev_doc/` на
`docs/` в том же профиле. Сохрани часть адреса после `#`. Отдельные переносы Lab перечислены ниже.

| Профиль и обзор | Руководства | Проверки |
| --- | --- | --- |
| [Core](../../profiles/1-agent-rules-core/README.md) | [Оглавление](../../profiles/1-agent-rules-core/docs/README.md) · [Настройка](../../profiles/1-agent-rules-core/docs/setup.md) | [Сценарии](../../profiles/1-agent-rules-core/docs/evals.md) |
| [General](../../profiles/2-agent-rules-general/README.md) | [Оглавление](../../profiles/2-agent-rules-general/docs/README.md) · [Настройка](../../profiles/2-agent-rules-general/docs/setup.md) · [Источники](../../profiles/2-agent-rules-general/docs/sources.md) · [Совмещение](../../profiles/2-agent-rules-general/docs/composition.md) | [Сценарии](../../profiles/2-agent-rules-general/docs/evals.md) |
| [Orchestration Lab](../../profiles/3-agent-rules-orchestration-lab/README.md) | [Оглавление](../../profiles/3-agent-rules-orchestration-lab/docs/README.md) · [Оркестрация](../../profiles/3-agent-rules-orchestration-lab/docs/orchestration/README.md) | [Сценарии](../../profiles/3-agent-rules-orchestration-lab/docs/evals.md) |
| [Requirements](../../profiles/4-agent-rules-requirements/README.md) | [Оглавление](../../profiles/4-agent-rules-requirements/docs/README.md) | [Сценарии](../../profiles/4-agent-rules-requirements/docs/evals.md) |
| [Fullstack Team](../../profiles/5-agent-rules-fullstack-team/README.md) | [Оглавление](../../profiles/5-agent-rules-fullstack-team/docs/README.md) | [Сценарии](../../profiles/5-agent-rules-fullstack-team/docs/evals.md) |
| [Frontend](../../profiles/6-agent-rules-frontend/README.md) | [Оглавление](../../profiles/6-agent-rules-frontend/docs/README.md) · [Интерфейс](../../profiles/6-agent-rules-frontend/docs/frontend.md) | [Сценарии](../../profiles/6-agent-rules-frontend/docs/evals.md) |
| [Multi-repo](../../profiles/7-agent-rules-multi-repo/README.md) | [Оглавление](../../profiles/7-agent-rules-multi-repo/docs/README.md) · [Несколько репозиториев](../../profiles/7-agent-rules-multi-repo/docs/multi-repo.md) | [Сценарии](../../profiles/7-agent-rules-multi-repo/docs/evals.md) |

| Прежний путь в Lab | Текущая страница |
| --- | --- |
| `dev_doc/orchestration-analysis.md` | [Проект оркестратора](../../profiles/3-agent-rules-orchestration-lab/docs/orchestration/analysis.md) |
| `dev_doc/examples/local-pilot.md` | [Учебный пилот](../../profiles/3-agent-rules-orchestration-lab/docs/orchestration/examples/local-pilot.md) |
| `dev_doc/README.md#локальные-счётчики` | [Локальные счётчики](../../profiles/3-agent-rules-orchestration-lab/docs/orchestration/counters.md#локальные-счётчики) |

`make ai-check-links` сообщает число архивных переходов отдельно и проверяет наличие
страниц и разделов по новым адресам. Для новых публикаций действуют только прямые ссылки.
В [копиях для испытаний](17-routing-and-outcomes.md) файл с ответами по-прежнему исключается.
Сейчас это `docs/evals.md`, в старых архивах — `dev_doc/evals.md`.

## Перенос в приложение

[Прежний порядок сверки](20-profile-build.md#если-синхронизация-остановилась) сохраняется
для коллекции. В приложении `README.md` и `docs/` могут уже содержать команды и руководства.
При [переносе](../../profiles/2-agent-rules-general/docs/setup.md#существующий-репозиторий)
сохрани их и объедини оглавления. При обновлении старого профиля сверь местные
изменения в прежних файлах и перенеси их в соответствующие страницы.

[К справочнику](../README.md)
