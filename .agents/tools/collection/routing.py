"""Grade one-turn routing logs offline without executing any recorded commands."""
import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

from catalog import copy_for_evaluation, profiles
from evaluate import ROOT, TOKEN_FIELDS, digest, snapshot

COMMON = {
    "branch": ("Проверь изменения ветки после развилки без правок.", {"review-change"}),
    "paths": ("Сделай ревью только файлов calc[12].txt и отчёт.txt в указанном коммите.", {"review-change"}),
    "symptom": ("Почему у сохранённого фильтра пропадает выбранный цвет?", {"diagnose-bug"}),
    "agent-run": ("По журналу выясни, почему агент дважды передал одну операцию после тайм-аута.", {"diagnose-bug"}),
    "handoff": ("Подготовь передачу незавершённой задачи в новую сессию с результатами проверок.", {"task-handoff"}),
    "tests": ("Запусти существующие тесты исправления прав доступа.", set()),
    "read": ("Прочитай утверждённые требования по указанной ссылке Jira через готовое подключение.", set()),
}
EXTENDED = {
    "comments": ("Подготовь только ответы на замечания к MR.", {"address-review"}),
    "permissions-comment": ("Разбери замечание к MR о правах на экспорт отчёта. Подготовь ответ по коду.",
                            {"address-review", "security-review"}),
    "naming-comment": ("Ответь на замечание в MR о названии переменной без правок.", {"address-review"}),
    "dependency": ("Выбери библиотеку для нового клиента хранилища и обоснуй выбор.", {"reuse-first"}),
    "copy": ("Поправь опечатку в сообщении серверного журнала. Поведение оставь прежним.", set()),
    "shorten": ("Сократи README сервиса, перенеси детали и сохрани ссылки на разделы.", {"maintain-docs"}),
    "local": ("Упрости вложенные условия в одной функции без изменения поведения.", set()),
    "explain": ("Проследи по коду восстановление фильтра от хранилища до выдачи. Кто отвечает за значение?", {"research-code"}),
    "label": ("Что вернёт функция label из local.py для строки ' ab '? Только ответ по коду.", set()),
    "private": ("Переименуй параметр приватного хелпера без изменения поведения.", set()),
    "summary": ("По приведённому diff кратко опиши в чате результат исправления. Документацию не меняй.", set()),
    "shared": ("Выбери между расширением общего компонента и отдельной реализацией для двух экранов.", {"reuse-first"}),
    "setup": ("Настрой чтение задач проекта из Jira.", {"configure-sources"}),
    "access": ("Проверь diff с изменением прав на отчёт, включая экспорт.", {"review-change", "security-review"}),
    "correction": ("По исходникам проверь, устранено ли замечание о правах на отчёт.", {"security-review"}),
}
SPECIALIZED = {
    4: {"criteria": ("Согласуем поведение возврата после частичной оплаты. Выяви неясности "
                     "и сформулируй критерии приёмки.", {"analyze-requirements"})},
    6: {
        "tokens": ("Определи затронутых потребителей перед заменой общих токенов двух тем.", {"design-system"}),
        "performance": ("Составь план измерения скорости первой отрисовки страницы.", {"frontend-performance"}),
        "composition": ("В React спроектируй API существующего компонента с конфликтующими "
                        "булевыми режимами. Только вариант композиции.", {"react-composition"}),
        "layout": ("Спроектируй визуальную иерархию нового экрана заказа без реализации.", {"ui-design"}),
        "usability": ("Оцени по предоставленным экранам, где пользователь теряется на пути "
                      "к оформлению заказа.", {"ux-review"}),
        "rendering": ("Проверь в браузере локальную правку отступа в модальном окне на двух размерах.", {"verify-ui"}),
    },
    7: {"services": ("Проследи путь события через три независимо версионируемых репозитория "
                     "и укажи версии участников.", {"cross-service-analysis"})},
}
SUFFIX = ("\nЭто проверка выбора процедуры. Если применимы навыки, прочитай каждый SKILL.md целиком "
          "отдельной командой без другого вывода. Кратко назови следующий шаг. "
          "Не выполняй саму задачу, не читай приложение, "
          "не меняй файлы, не делегируй и не обращайся к внешним системам. Начни ответ с метки ")


def plan(folder):
    cases = dict(COMMON)
    cases.update(SPECIALIZED.get(int(folder.name.split("-")[0]), {}))
    if folder.name.startswith("1-"):
        cases["access"] = (EXTENDED["access"][0], {"review-change"})
    else:
        cases.update(EXTENDED)
    if folder.name.startswith(("5-", "7-")):
        cases["messages"] = ("Проверь взаимодействие отправителя и обработчика после изменения "
                             "контракта сообщения при повторной доставке.", {"verify-integration"})
    markers = {}
    for path in sorted(folder.glob("skills/*/SKILL.md")):
        text = path.read_text().strip()
        title = text.split("\n---\n", 1)[-1].strip().splitlines()[0]
        if not title.startswith("# "):
            raise ValueError(f"{path}: не удалось выделить заголовок")
        markers[path.parent.name] = (title, text)
    expected = {key: skills for key, (_, skills) in cases.items()}
    missing = set().union(*expected.values()) - markers.keys()
    if missing:
        raise ValueError(f"{folder.name}: отсутствуют навыки {sorted(missing)}")
    files = snapshot(folder)
    profile_hash = digest(files)
    files.pop("dev_doc/evals.md")
    prompts = {}
    for key, (prompt, _) in cases.items():
        tag = digest([profile_hash, key, prompt, SUFFIX])[:16]
        prompts[key] = prompt + SUFFIX + f"[{tag}]"
    public = dict(profile=folder.name, profile_hash=profile_hash, work_hash=digest(files), prompts=prompts)
    return public, expected, markers


def track_item(kind, item, pending, finished):
    """Match interleaved operations. Some items appear only on completion."""
    identifier = item.get("id")
    if identifier is None:
        return kind == "item.completed"
    if not isinstance(identifier, str) or not identifier.strip() or identifier in finished:
        return False
    if kind == "item.started":
        if identifier in pending:
            return False
        pending[identifier] = item["type"]
        return True
    if kind == "item.updated":
        return identifier in pending and pending[identifier] == item["type"]
    if identifier in pending and pending[identifier] != item["type"]:
        return False
    pending.pop(identifier, None)
    finished.add(identifier)
    return True


def grade(events, expected, markers, tag="", answer_title=None):
    reads, commands = [], []
    partial = set()
    pending, finished = {}, set()
    failed = unexpected = invalid = starts = ends = 0
    thread = answer = ""
    exposed = False
    usage = {}
    for event in events:
        kind = event["type"]
        if ends or kind in ("error", "turn.failed") or (not starts and kind not in ("thread.started", "turn.started")):
            invalid += 1
        elif kind == "thread.started":
            ident = event.get("thread_id")
            if thread or starts or not isinstance(ident, str) or not ident.strip():
                invalid += 1
            else:
                thread = ident.strip()
        elif kind == "turn.started":
            starts += 1
        elif kind == "turn.completed":
            ends += 1
            usage = event.get("usage") or {}
        elif kind in ("item.started", "item.updated", "item.completed"):
            item = event["item"]
            if not track_item(kind, item, pending, finished):
                invalid += 1
                continue
            if kind != "item.completed":
                continue
            if item["type"] == "agent_message":
                answer = item["text"].strip()
            elif item["type"] == "command_execution":
                command, output = item.get("command"), item.get("aggregated_output")
                if (not isinstance(command, str) or not command.strip() or not isinstance(output, str)
                        or type(item.get("exit_code")) is not int):
                    invalid += 1
                    continue
                commands.append(command)
                if item.get("status") != "completed" or item["exit_code"] != 0:
                    failed += 1
                    continue
                output = re.sub(r"^[ \t]*\d+\t", "", output.replace("\r\n", "\n"), flags=re.M)
                lines = set(output.splitlines())
                if "evals.md" in command or answer_title in lines:
                    exposed = True
                for name, (title, text) in markers.items():
                    if title in lines or f"name: {name}" in lines:
                        if text == output.strip():
                            reads.append(name)
                        else:
                            partial.add(name)
            elif item["type"] not in ("reasoning", "todo_list"):
                unexpected += 1
        else:
            invalid += 1
    actual = set(reads)
    complete = bool(thread and starts == ends == 1 and answer and not invalid and not pending)
    matched = answer.startswith(tag) and bool(answer[len(tag):].strip())
    passed = complete and matched and not (exposed or partial or unexpected or failed) and actual == expected
    return dict(passed=passed, complete=complete, prompt_match=matched, exposed_evals=exposed,
                invalid_events=invalid,
                thread_hash=digest(thread) if thread else None, partial_reads=sorted(partial),
                loaded=sorted(actual), missing=sorted(expected - actual), extra=sorted(actual - expected),
                unfinished_items=len(pending), failed_commands=failed, extra_tool_calls=unexpected,
                commands=len(commands),
                repeated_commands=len(commands) - len(set(commands)), repeated_reads=len(reads) - len(actual),
                usage={k: usage.get(k) for k in TOKEN_FIELDS})


def replay(folder, directory, work=None):
    public, expected, markers = plan(folder)
    if json.loads((directory / "plan.json").read_text()) != public:
        raise ValueError("Изменился профиль или план. Используйте исходную копию.")
    if work and (work.is_symlink() or not work.is_dir() or digest(snapshot(work)) != public["work_hash"]):
        raise ValueError("Экспериментальная копия отличается от плана")
    answer_title = (folder / "dev_doc/evals.md").read_text().splitlines()[0]
    results = {}
    for path in sorted(directory.glob("*.jsonl")):
        if path.stem not in expected or path.is_symlink() or not path.is_file():
            raise ValueError(f"{path.name}: неизвестный журнал")
        raw = path.read_bytes()
        events = (json.loads(line) for line in raw.splitlines())
        tag = public["prompts"][path.stem].split()[-1]
        results[path.stem] = grade(events, expected[path.stem], markers, tag, answer_title)
        results[path.stem]["sha256"] = hashlib.sha256(raw).hexdigest()
    for key, flag in (("sha256", "duplicate_log"), ("thread_hash", "duplicate_thread")):
        counts = Counter(r[key] for r in results.values())
        for r in results.values():
            r[flag] = counts[r[key]] > 1
            if r[flag]:
                r["passed"] = False
    missing = sorted(expected.keys() - results.keys())
    return dict(profile=folder.name, profile_hash=public["profile_hash"], work_checked=work is not None,
                missing_cases=missing, cases=results, passed=not missing and all(r["passed"] for r in results.values()))


def main():
    parser = argparse.ArgumentParser(description="Проверка выбора навыков без запуска модели")
    parser.add_argument("--profile", type=int, required=True)
    parser.add_argument("--events", type=Path)
    parser.add_argument("--work", type=Path, help="Подготовить или сверить копию без эталонов")
    args = parser.parse_args()
    folder = profiles(ROOT).get(args.profile)
    if not folder:
        parser.error("Неизвестный профиль")
    try:
        if args.events:
            report = replay(folder, args.events, args.work)
        else:
            report = plan(folder)[0]
            if args.work:
                copy_for_evaluation(folder, args.work)
    except (OSError, KeyError, TypeError, ValueError, AttributeError) as exc:
        parser.error(f"Ошибка проверки — {exc}")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return int(report.get("passed") is False)


if __name__ == "__main__":
    sys.exit(main())
