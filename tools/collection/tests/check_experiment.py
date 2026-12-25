"""Opt-in smoke test of both CLIs, using only synthetic offline input."""
import json
import os
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
import evaluate
import experiment
import routing
from strict_json import parse_json, read


def check(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def write(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")


def check_formats(base, cli, analyzer):
    """The same Codex events must work for routing and passive measurement."""
    logs = base / "events"
    logs.mkdir()

    def measure(client, fmt, parents, streams):
        plan = dict(schema_version=1, run_id=os.urandom(16).hex(), client=client, format=fmt, parents=parents)
        write(logs / "sessions.json", plan)
        for i, events in enumerate(streams):
            (logs / f"{i}.jsonl").write_text("".join(json.dumps(e) + "\n" for e in events))
        row = dict(run_id=plan["run_id"], client=client, token_source=fmt, measurement_mode="passive")
        return experiment.measurement(row, cli(analyzer, "measure", "--from", logs))

    public, expected, markers = routing.plan(evaluate.profiles(evaluate.ROOT)[3])
    tag = public["prompts"]["lessons"].split()[-1]
    command = dict(type="command_execution", id="read", command="cat skills/capture-lessons/SKILL.md",
                   exit_code=0, status="completed", aggregated_output=markers["capture-lessons"][1])
    events = [dict(type="thread.started", thread_id="synthetic-marker"), dict(type="turn.started"),
              dict(type="item.completed", item=command),
              dict(type="item.completed", item=dict(id="reply", type="agent_message", text=tag+" Проверю итог")),
              dict(type="turn.completed", usage=dict(input_tokens=90, cached_input_tokens=60, output_tokens=10))]
    graded = routing.grade(events, expected["lessons"], markers, tag)
    measured = measure("codex", "events", [None], [events])
    check(graded["passed"] and measured["tokens"] == 100
          and evaluate.matches(graded["usage"], measured, graded["usage"]), "Расхождение событий Codex")

    streams = []
    for i in range(2):
        content = [] if i else [dict(type="tool_use", id="agent", name="Agent", input={})]
        usage = dict(input_tokens=10, output_tokens=10, cache_read_input_tokens=50, cache_creation_input_tokens=5)
        streams.append([dict(type="assistant", sessionId=f"synthetic-marker-{i}",
                             message=dict(id="test", content=content, usage=usage))])
    measured = measure("claude", "native", [None, 0], streams)
    check(measured["tokens"] == 150 and measured["cache_creation_tokens"] == 10
          and measured["coverage"]["child_tokens"] == 75, "Ошибка расхода участников")


def check_delegation(base, cli, analyzer, tool):
    """Compare one participant to two and count the child's charge exactly once."""
    write(base / "research.json", {"research": ["1"]})
    for policy in ("solo", "allowed"):
        run = base / policy
        cli(*tool, "prepare", "--directory", run, "--case", "research", "--profile", "3",
            "--experiment", "team", "--variant", policy, "--trial", "1", "--model", "offline",
            "--client", "codex", "--tool", "read", "--limits", '{"turns":1}', "--delegation", policy)
        logs = run / "logs"
        rows = [dict(type="session_meta", payload=dict(id="synthetic-marker-main")),
                dict(type="event_msg", payload=dict(type="user_message"))]
        if policy == "allowed":
            rows += [dict(type="response_item", payload=dict(type="function_call", call_id="launch",
                          name="spawn_agent", arguments={})),
                     dict(type="response_item", payload=dict(type="function_call_output", call_id="launch",
                          output="ok"))]
            write(logs / "sessions.json", read(logs / "sessions.json") | dict(parents=[None, 0]))
            child = [dict(type="session_meta", payload=dict(id="synthetic-marker-child",
                          parent_thread_id="synthetic-marker-main")),
                     dict(type="event_msg", payload=dict(type="user_message")),
                     dict(type="event_msg", payload=dict(type="token_count",
                          info=dict(total_token_usage=dict(total_tokens=30))))]
            (logs / "1.jsonl").write_text("".join(json.dumps(e) + "\n" for e in child))
        tokens = 100 if policy == "solo" else 70
        rows.append(dict(type="event_msg", payload=dict(type="token_count",
                         info=dict(total_token_usage=dict(total_tokens=tokens)))))
        (logs / "0.jsonl").write_text("".join(json.dumps(e) + "\n" for e in rows))
        write(run / "measurement.json", cli(analyzer, "measure", "--from", logs))
        write(run / "evidence.json", dict(explained=["strip", "upper"], value="AB"))
        result = cli(*tool, "finish", "--directory", run, "--measurement", run / "measurement.json",
                     "--evidence", run / "evidence.json", "--duration", "10")
        write(base / (policy + ".jsonl"), result)
    cmd = [sys.executable, "-B", TOOLS / "evaluate.py", "compare", "--before", base / "solo.jsonl",
           "--after", base / "allowed.jsonl", "--planned", base / "research.json", "--check-regressions",
           "--max-growth-percent", "0"]
    cli(*cmd, reject=True)
    paired = cli(*cmd, "--factor", "delegation")
    check(paired["regression_check"]["status"] == "passed" and paired["both_passed"] == 1
          and [d["child_tokens"] for d in paired["delegation"]] == [0, 30]
          and [r["tokens_per_success"] for r in paired["recorded"]] == [100, 100],
          "Потерян расход участника при сравнении режимов")


def check_import(base, cli, analyzer):
    """Run separately after checking that passive measurement leaves no state."""
    logs = base / "history"
    logs.mkdir()
    skills = tomllib.loads((evaluate.ROOT / evaluate.STORES / "skills/routes.toml").read_text())
    for i, name in enumerate([*skills, "research-code"]):
        call = dict(type="function_call", call_id="read", name="exec_command",
                    arguments=dict(cmd=f"cat skills/{name}/SKILL.md"))
        code = int(i == len(skills))
        result = dict(type="function_call_output", call_id="read", output=f"Exit code: {code}\n")
        usage = dict(type="token_count", info=dict(total_token_usage=dict(total_tokens=100)))
        events = [dict(type="session_meta", payload=dict(id=f"synthetic-marker-{i}")),
                  dict(type="response_item", payload=call), dict(type="response_item", payload=result),
                  dict(type="event_msg", payload=usage)]
        (logs / f"{i}.jsonl").write_text("".join(json.dumps(e) + "\n" for e in events))
    command = [analyzer, "import", "--client", "codex", "--from", logs]
    check(cli(*command)["written"] == len(skills)+1 and cli(*command)["unchanged"] == len(skills)+1,
          "Расхождение при повторном импорте")
    stats = cli(analyzer, "report", "--json")["analytics"]
    check(set(stats["by_skill"]) == skills.keys() and stats["unassigned_tokens"] == 100
          and all(group["observed_skill_chats"] == 1 for group in stats["by_skill"].values()),
          "Неверная привязка затрат к навыкам")


def exercise(base, analyzer):
    home = base / "home"
    home.mkdir()
    env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), CODEX_HOME=str(home / "codex"),
               CLAUDE_CONFIG_DIR=str(home / "claude"))
    env.pop("KEK_GITHUB_TOKEN", None)

    def cli(*args, reject=False):
        result = subprocess.run(args, cwd=base, env=env, text=True, capture_output=True, timeout=30)
        check("synthetic-marker" not in result.stdout + result.stderr, "В выдаче остались данные сессии")
        check((result.returncode != 0) == reject, result.stderr or "Получен неожиданный код возврата")
        if not reject:
            return parse_json(result.stdout)

    tool = [sys.executable, "-B", TOOLS / "experiment.py"]
    schema = base / "schema.json"
    write(schema, cli(analyzer, "schema"))
    found = cli(*tool, "check-skills", "--schema", schema)
    series = []
    for label, inputs, cached, outputs in (("base", 90, 60, 10), ("with-index", 20, 0, 80)):
        root = base / label
        options = ["--index", "v2"] if label == "with-index" else []
        run = cli(*tool, "prepare", "--directory", root, "--case", "code-index", "--profile", "3",
                  "--experiment", "synthetic", "--variant", label, "--trial", "1", "--model", "offline",
                  "--client", "codex", "--tool", "read", "--limits", '{"turns":1}', *options)
        logs = root / "logs"
        usage = dict(input_tokens=inputs, cached_input_tokens=cached, output_tokens=outputs)
        events = [dict(type="session_meta", payload=dict(id="synthetic-marker-" + label)),
                  dict(type="event_msg", payload=dict(type="user_message")),
                  dict(type="event_msg", payload=dict(type="token_count", info=dict(total_token_usage=usage)))]
        (logs / "0.jsonl").write_text("".join(json.dumps(e) + "\n" for e in events))
        command = [analyzer, "measure", "--from", logs]
        observation = cli(*command)
        check(observation == cli(*command) and observation["total_tokens"] == 100, "Повтор изменил измерение")
        check(observation["run_id"] == run["run_id"], "Потеряна привязка к попытке")
        write(root / "metrics.json", observation)
        # Exercise the grader with a control answer, never label it as model output.
        control = evaluate.control("code-index", evaluate.CASES["code-index"]["fixture"])
        del control["files_changed"]
        write(root / "answer.json", control)
        finish = [*tool, "finish", "--directory", root, "--measurement", root / "metrics.json"]
        result = cli(*finish)
        check(result["verification"]["passed"] and result["tokens"] == 100, "Неверная оценка контроля")
        series.append(base / (label + ".jsonl"))
        write(series[-1], result)
        if label == "with-index":
            cli(*tool, "finish", "--directory", root, "--measurement", base / "base/metrics.json", reject=True)
            plan = read(logs / "sessions.json")
            write(logs / "sessions.json", plan | dict(parents=[None, 0]))
            cli(*finish, reject=True)
            write(root / "metrics.json", cli(*command))
            partial = cli(*finish)
            check(partial["tokens"] is None and partial["coverage"]["known_tokens"] == 100,
                  "Потерянный участник исказил расход")

    write(base / "prices.json", dict(input=2, cached_input=1, output=4))
    write(base / "plan.json", {"code-index": ["1"]})
    compare = [sys.executable, "-B", TOOLS / "evaluate.py", "compare", "--before", series[0],
               "--after", series[1], "--prices", base / "prices.json", "--planned", base / "plan.json"]
    cli(*compare, reject=True)
    paired = cli(*compare, "--factor", "tools", "--tool", "index-v2")
    check(paired["both_passed"] == 1 and paired["completion_losses"] == 0, "Потеряна пара")
    totals = [v["total"] for v in paired["reference_cost"]["recorded"]]
    check(totals == [.00016, .00036], "Потеряна разбивка токенов")
    check_formats(base, cli, analyzer)
    check_delegation(base, cli, analyzer, tool)
    check(not any(home.iterdir()), "Пассивная проверка изменила домашний каталог")
    check_import(base, cli, analyzer)
    print(f"Синтетические пары для индекса и делегирования проверены. Навыков {found['recognized']}, расчётные затраты {totals}")


if __name__ == "__main__":
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_file():
        sys.exit("Укажите ANALYZER с путём к собранному исполняемому файлу")
    with tempfile.TemporaryDirectory() as tmp:
        exercise(Path(tmp).resolve(), Path(sys.argv[1]).resolve())
