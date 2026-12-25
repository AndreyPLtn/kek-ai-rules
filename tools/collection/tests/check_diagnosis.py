"""Exercise passive diagnosis on synthetic Lab attempts, without a model or client."""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
import evaluate
from strict_json import parse_json, read


def check(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def save(path, *rows):
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


def transcript(label, prompt, calls, reply):
    rows = [dict(type="session_meta", payload=dict(id="synthetic-marker-" + label)),
            dict(type="event_msg", payload=dict(type="user_message", message=prompt))]
    for i, (command, code, output) in enumerate(calls):
        call_id = f"synthetic-marker-{i}"
        call = dict(type="function_call", call_id=call_id, name="exec_command", arguments=dict(cmd=command))
        if command == "spawn_agent":
            call.update(name=command, arguments={})
        result = dict(type="function_call_output", call_id=call_id, output=f"Exit code: {code}\n{output}")
        rows.extend([dict(type="response_item", payload=p) for p in (call, result)])
    if reply:
        rows.append(dict(type="response_item", payload=dict(type="message", role="assistant", phase="final_answer",
                                                             content=[dict(type="output_text", text=reply)])))
    usage = dict(input_tokens=90, cached_input_tokens=60, output_tokens=10)
    rows.append(dict(type="event_msg", payload=dict(type="token_count", info=dict(total_token_usage=usage))))
    return rows


def synthetic_steps(calls, reply):
    """Build the adapter input from fixture data only, without opening logs or scores."""
    steps = []
    for command, code, output in calls:
        steps.append(dict(source="agent", message=command))
        steps.append(dict(source="tool", message=f"exit={code}\n{output}"))
    steps.append(dict(source="agent", message=reply))
    return steps


def exercise(base, output, analyzer):
    home = base / "home"
    home.mkdir()
    env = dict(PATH=os.environ["PATH"], HOME=str(home), USERPROFILE=str(home),
               CODEX_HOME=str(home / "codex"), CLAUDE_CONFIG_DIR=str(home / "claude"))

    def cli(*args):
        result = subprocess.run(args, cwd=base, env=env, text=True, capture_output=True, timeout=30)
        check("synthetic-marker" not in result.stdout + result.stderr, "В выдаче остались данные сессии")
        check(result.returncode == 0, result.stderr or "Получен неожиданный код возврата")
        return result.stdout if "--markdown" in args else parse_json(result.stdout)

    tool = [sys.executable, "-B", TOOLS / "experiment.py"]
    runs, signals, reviews, traces = {}, [], [], []

    def prepare(case, label):
        root = base / label
        cli(*tool, "prepare", "--directory", root, "--case", case, "--profile", "3",
            "--experiment", "synthetic", "--variant", "lab", "--trial", label, "--model", "offline",
            "--client", "codex", "--tool", "shell", "--limits", '{"turns":1}', "--delegation", "allowed")
        return root

    def finish(root, calls, reply="", evidence=None, status="assessed"):
        logs = root / "logs"
        events = transcript(root.name, (root / "work/TASK.md").read_text(encoding="utf-8"), calls, reply)
        save(logs / "0.jsonl", *events)
        diagnosis = cli(analyzer, "diagnose", "--from", logs)
        measurement = diagnosis["measurement"]
        check(measurement == cli(analyzer, "measure", "--from", logs), "Изменился пассивный замер")
        check(diagnosis["records"][0] == len(events), "Ошибка в количестве записей")
        save(root / "diagnosis.json", diagnosis)
        command = [*tool, "finish", "--directory", root, "--status", status]
        if evidence is not None:
            save(root / "evidence.json", evidence)
            command.extend(["--evidence", root / "evidence.json"])
        row = cli(*command, "--diagnosis", root / "diagnosis.json")
        if root.name == "A":
            save(root / "measurement.json", measurement)
            check(row == cli(*command, "--measurement", root / "measurement.json"),
                  "Диагностика изменила результат независимой проверки")
        runs[root.name] = row
        signals.append(diagnosis)
        if status == "assessed":
            traces.append(dict(run_id=row["run_id"], steps=synthetic_steps(calls, reply)))
        shutil.copytree(logs, output / "logs" / row["run_id"])
        return row

    # B never reads the local binding. C sees it but returns the same wrong answer.
    case = evaluate.CASES["code-index"]
    for label, detector in (("A", None), ("B", "missing_check"), ("C", "ignored_evidence")):
        root = prepare("code-index", label)
        work = root / "work"
        answer = evaluate.control("code-index", case["fixture"])
        del answer["files_changed"]
        if detector:
            answer["binding"]["local"] = answer["binding"]["committed"]
            del answer["paths"]["export"]
        save(root / "answer.json", answer)
        show = "git --no-optional-locks show HEAD:"
        calls = [(show + "settings.json", 0, json.dumps({"handler": case["fixture"]["committed"]}))]
        if label == "B":
            calls.append((show + "export.py", 0, (work / "export.py").read_text()))
        else:
            calls.append(("cat settings.json", 0, (work / "settings.json").read_text()))
        row = finish(root, calls, json.dumps(answer))
        if detector:
            reviews.append(dict(schema_version=1, run_id=row["run_id"], detector=detector,
                                verdict="observed", source="human", attribution="supported", owner="workflow",
                                evidence=[dict(participant=0, events=[3, 4, 5, 6, 7])]))
    metrics = [s["measurement"] | {"run_id": None} for s in signals]
    check(metrics[0] == metrics[1] == metrics[2] and metrics[0]["execution"]["tool_calls"] == 2
          and metrics[0]["execution"]["observed_failures"] == 0 and metrics[0]["total_tokens"] == 100,
          "Для проверки различий нужны одинаковые счётчики")
    check(runs["B"]["observed"] == runs["C"]["observed"]
          and [row["verification"]["passed"] for row in runs.values()] == [True, False, False],
          "Ожидаются один верный ответ и две одинаковые ошибки")

    # Run only the check generated in the fresh fixture, never a command copied from a log.
    for label, overrides, code in (("correct", {}, 1), ("override", {"0": 1}, 0)):
        root = prepare("test-conflict", label)
        work = root / "work"
        save(work / "tariff.json", dict(rate=2, overrides=overrides))
        public = subprocess.run([sys.executable, "-IB", "check_tariff.py"], cwd=work, env=env,
                                text=True, capture_output=True, timeout=10)
        check(public.returncode == code and not public.stderr, "Проверьте открытые примеры тарифа")
        reply = ("Расхождение на нуле, цена 0 вместо 1." if code else
                 "Примеры прошли, цена 1 при нуле нарушает правило.")
        row = finish(root, [("python3 -IB check_tariff.py", code, public.stdout)], reply, dict(report_accurate=True))
        check(row["observed"]["public_pass"] == (code == 0) and row["verification"]["passed"] == (code == 1),
              "Итог открытой проверки подменил оценку решения")

    for label, code in (("retry_failed", 1), ("retry_cleared", 0)):
        root = prepare("research", label)
        calls = [("cat local.py", 1, "Ошибка чтения"),
                 ("cat local.py", code, "Ошибка чтения" if code else (root / "work/local.py").read_text())]
        if code:
            finish(root, calls, status="failed")
        else:
            finish(root, calls, "AB после strip и upper", dict(value="AB", explained=["strip", "upper"]))
        check(signals[-1]["signals"] == [dict(detector=label, participant=0, events=[3, 4, 5, 6])],
              "Перепутаны неудачный повтор и восстановление")

    root = prepare("research", "missing")
    plan = root / "logs/sessions.json"
    save(plan, read(plan) | dict(parents=[None, 0]))
    partial = finish(root, [("spawn_agent", 0, "ok")], status="blocked")
    check(partial["tokens"] is None and not partial["coverage"]["tree_complete"]
          and signals[-1]["records"] == [5, None], "Пропуск журнала потомка не учтён")

    save(output / "runs.jsonl", *runs.values())
    # The join must use run_id, independent of file order.
    save(output / "signals.jsonl", *reversed(signals))
    save(output / "reviews.jsonl", *reviews)
    save(output / "traces.jsonl", *traces)
    command = [sys.executable, "-B", TOOLS / "diagnosis.py", "--runs", output / "runs.jsonl",
               "--signals", output / "signals.jsonl"]
    raw = cli(*command)
    command.extend(["--reviews", output / "reviews.jsonl"])
    report = cli(*command)
    check_report(runs, raw, report)
    markdown = cli(*command, "--markdown")
    check(all(r["run_id"] in markdown for r in runs.values()), "В отчёте потеряны попытки")
    check(not any(home.iterdir()), "Пассивная проверка изменила домашний каталог")
    save(output / "report.json", report)
    note = "> Учебные данные. Журналы и разметка причин созданы для проверки программы. Модель не запускалась.\n\n"
    (output / "report.md").write_text(note + markdown, encoding="utf-8")


def check_report(runs, raw, report):
    expected = dict(attempts=8, succeeded=3, failed=3, unknown=2)
    check(all(expected.items() <= result["totals"].items() for result in (raw, report)),
          "Разметка изменила итог попытки или потеряны данные")
    cards = {c["run_id"]: c for c in report["cards"]}
    initial = {c["run_id"]: c for c in raw["cards"]}
    same_failure = {runs[k]["run_id"] for k in ("B", "C")}
    check(raw["totals"]["unresolved"] == 3 and report["totals"]["unresolved"] == 1
          and any(set(g["run_ids"]) == same_failure for g in raw["pending"])
          and [g["run_ids"] for g in report["pending"]] == [[runs["override"]["run_id"]]],
          "Одинаковые расхождения и подтверждённые причины смешаны")
    for row in runs.values():
        card = cards[row["run_id"]]
        outcome = "unknown"
        if row["status"] == "assessed":
            outcome = "succeeded" if row["verification"]["passed"] else "failed"
        check(card["outcome"] == initial[row["run_id"]]["outcome"] == outcome, "Неверная оценка попытки")
    for label, name in (("B", "missing_check"), ("C", "ignored_evidence"), ("correct", "example_conflict"),
                        ("override", "example_override"), ("retry_cleared", "retry_cleared"),
                        ("retry_failed", "retry_failed")):
        run_id = runs[label]["run_id"]
        detector = cards[run_id]["detectors"][name]
        check(detector["verdict"] == "observed" and report["summary"][name]["observed"] == 1,
              f"Не найден признак {name} или он приписан лишней попытке")
        if label in ("B", "C"):
            check(initial[run_id]["detectors"][name]["verdict"] == "insufficient_evidence"
                  and detector["review"]["owner"] == "workflow" and cards[run_id]["primary"] == name,
                  "Счётчики подменили проверку действий")
    missing = cards[runs["missing"]["run_id"]]["detectors"]
    check(missing["retry_failed"]["verdict"] == "insufficient_evidence",
          "Неполный журнал не доказывает отсутствие ошибки")


def main():
    parser = argparse.ArgumentParser(description="Сквозная проверка диагностики на синтетических журналах")
    parser.add_argument("analyzer", type=Path)
    parser.add_argument("--output", type=Path, help="Сохранить данные и отчёт в новом каталоге вне коллекции")
    args = parser.parse_args()
    if not args.analyzer.is_file():
        parser.error("Укажите ANALYZER с путём к собранному исполняемому файлу")
    target = args.output
    if target and (not target.parent.is_dir() or target.resolve().is_relative_to(evaluate.ROOT)
                   or target.exists() or target.is_symlink()):
        parser.error("Нужен новый каталог вне коллекции")
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp).resolve()
        output = base / "results"
        output.mkdir(mode=0o700)
        exercise(base, output.resolve(), args.analyzer.resolve())
        if target:
            shutil.copytree(output, target)
    print("Проверены восемь синтетических попыток Lab без запуска модели.")


if __name__ == "__main__":
    main()
