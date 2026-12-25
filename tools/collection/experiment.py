"""Join a prepared task, passive measurements and independent evidence offline."""
import argparse
import json
import math
import secrets
import subprocess
import tomllib
from pathlib import Path

import evaluate
from paths import ROOT, STORES
from strict_json import parse_json, read


def check_skills(schema):
    """Use a selected public schema, never an implicit checkout or client home."""
    routes = tomllib.loads((ROOT / STORES / "skills/routes.toml").read_text(encoding="utf-8"))
    fields = schema["properties"]
    enums = (fields["observed_skills"]["items"]["enum"],
             fields["history"]["properties"]["skills"]["items"]["enum"],
             fields["agent_reports"]["items"]["properties"]["skill"]["enum"])
    if any(not isinstance(items, list) or not all(isinstance(s, str) for s in items)
           or len(items) != len(set(items)) for items in enums):
        raise ValueError("Проверьте словари схемы")
    if any(set(items) != set(enums[0]) for items in enums):
        raise ValueError("Словари навыков в схеме расходятся")
    missing = routes.keys() - set(enums[0])
    if missing:
        raise ValueError("Отсутствуют навыки — " + ", ".join(sorted(missing)))
    return {"recognized": len(routes)}


def write_new(path, value):
    with path.open("x", encoding="utf-8") as out:
        json.dump(value, out, ensure_ascii=False, indent=2, allow_nan=False)
        out.write("\n")


def prepare(args):
    folder = args.directory
    if folder.resolve().is_relative_to(ROOT) or folder.resolve().is_relative_to(args.root.resolve()):
        raise ValueError("Нужен новый каталог вне коллекции и профилей")
    tools = args.tool.copy()
    if args.index:
        tools.append("index-" + args.index)
    if (args.format == "events" and args.client != "codex" or not args.model.strip()
            or any(not v.strip() for v in [args.experiment, args.variant, args.trial, *tools])
            or set(args.tool) & {"index-v1", "index-v2"} or len(tools) != len(set(tools))):
        raise ValueError("Проверьте вариант, формат клиента и набор инструментов. Для снимка нужен --index")
    limits = parse_json(args.limits)
    if not isinstance(limits, dict) or not limits:
        raise ValueError("Укажите условия запуска в --limits как непустой объект JSON")
    folder.mkdir(mode=0o700)
    row = evaluate.case_record(args.root.resolve(), args.profile, args.case, "prepare",
                               folder / "work", index=args.index)
    if args.index:
        write_new(folder / "index.json", row.pop("index"))
    row.update(schema_version=1, experiment_id=args.experiment, run_id=secrets.token_hex(16),
               trial=args.trial, variant=args.variant, client=args.client, model=args.model,
               tools=sorted(tools), limits=limits, measurement_mode="passive", token_source=args.format)
    write_new(folder / "run.json", row)
    logs = folder / "logs"
    logs.mkdir(mode=0o700)
    write_new(logs / "sessions.json", dict(schema_version=1, run_id=row["run_id"], client=row["client"],
                                           format=row["token_source"], parents=[None]))
    return row


def require(condition):
    if not condition:
        raise ValueError("Проверьте принадлежность, полноту и согласованность измерений")


def measurement(row, data):
    """Consume only allowlisted counters. No session outcome is evidence of success."""
    require(isinstance(data, dict) and set(data) == {
        "schema_version", "run_id", "client", "measurement_mode", "format", "coverage", "usage",
        "total_tokens", "execution", "unfinished_calls", "service_calls", "parents"})
    require(type(data["schema_version"]) is int and data["schema_version"] == 1
            and evaluate.valid_run_id(data["run_id"]) and data["run_id"] == row["run_id"]
            and data["client"] == row["client"] and data["measurement_mode"] == row["measurement_mode"] == "passive"
            and data["format"] == row["token_source"] and data["format"] in ("native", "events"))
    coverage, usage, execution = data["coverage"], data["usage"], data["execution"]
    evaluate.check_execution(execution, data["unfinished_calls"])
    require(type(data["service_calls"]) is int and data["service_calls"] >= 0)
    if data["service_calls"]:
        raise ValueError("Служебные вызовы обратной связи несовместимы с пассивным прогоном")
    require(isinstance(coverage, dict) and set(coverage) == {
        "sessions", "read_sessions", "measured_sessions", "tree_complete", "known_tokens",
        "main_tokens", "child_tokens"})
    numeric = ("sessions", "read_sessions", "measured_sessions", "known_tokens")
    require(all(type(coverage[k]) is int and coverage[k] >= 0 for k in numeric))
    n, read_count, metered = (coverage[k] for k in ("sessions", "read_sessions", "measured_sessions"))
    complete = coverage["tree_complete"]
    require(type(complete) is bool and 0 <= metered <= read_count <= n and 1 <= n <= 1024)
    parents = data["parents"]
    require(isinstance(parents, list) and len(parents) == n and parents[0] is None
            and all(type(parent) is int and 0 <= parent < i for i, parent in enumerate(parents[1:], 1)))
    require(not complete or read_count == n and execution["delegations"] == n - 1)
    total, main, children = data["total_tokens"], coverage["main_tokens"], coverage["child_tokens"]
    pieces = {"input_tokens", "cached_input_tokens", "cache_creation_tokens", "output_tokens"}
    require(isinstance(usage, dict) and pieces | {"status"} <= usage.keys() <= pieces | {"status", "reasoning_tokens"})
    for value in [total, main, children, *(v for k, v in usage.items() if k != "status")]:
        require(value is None or type(value) is int and 0 <= value <= coverage["known_tokens"])
    require((metered > 0 or coverage["known_tokens"] == 0 and main is None) and (metered != n or main is not None))
    if total is None:
        require(children is None and (not complete or metered < n))
        require(usage["status"] in ("reset", "partial" if metered else "missing"))
        require(all(v is None for k, v in usage.items() if k != "status"))
    else:
        require(complete and metered == n and children is not None and total == main + children == coverage["known_tokens"])
        require(n != 1 or children == 0)
        require(usage["status"] == ("complete" if all(usage[k] is not None for k in pieces) else "partial"))
    metrics = {k: v for k, v in usage.items() if k != "status"}
    metrics.update(parents=parents, tokens=total, token_status=usage["status"], coverage=coverage, execution=execution,
                   unfinished_calls=data["unfinished_calls"])
    if complete:
        metrics["delegations"] = execution["delegations"]
    evaluate.check_metrics(metrics, row["run_id"])
    return metrics


def check_manifest(row):
    require(isinstance(row, dict) and row.get("scenario_id") in evaluate.PREPARABLE)
    keys = {"schema_version", "experiment_id", "run_id", "variant", "trial", "profile", "profile_hash",
            "scenario_id", "scenario_hash", "fixture_hash", "model", "client", "limits", "tools",
            "measurement_mode", "token_source"}
    if row["scenario_id"] in evaluate.GIT_CASES:
        keys.add("git_state_hash")
    require(row.keys() == keys and type(row["schema_version"]) is int and row["schema_version"] == 1)
    require(evaluate.valid_run_id(row["run_id"]) and row["measurement_mode"] == "passive")
    require(row["client"] in ("codex", "claude") and (row["token_source"] == "native"
            or row["client"] == "codex" and row["token_source"] == "events"))
    require(isinstance(row["limits"], dict) and row["limits"] and isinstance(row["tools"], list))
    require(all(isinstance(row[k], str) and row[k].strip() for k in keys - {"tools", "limits", "schema_version"}))
    require(all(isinstance(s, str) and s.strip() for s in row["tools"]) and row["tools"] == sorted(set(row["tools"])))


def finish(args):
    folder = args.directory
    row = read(folder / "run.json")
    check_manifest(row)
    name = row["scenario_id"]
    number = int(row["profile"].split("-")[0])
    root = args.root.resolve()
    identity = evaluate.case_record(root, number, name, "manifest")
    if not evaluate.matches(identity, row, identity):
        raise ValueError("Исходный профиль, задача или проект изменились")
    index = folder / "index.json"
    versions = set(row["tools"]) & {"index-v1", "index-v2"}
    if versions:
        require(len(versions) == 1 and name == "code-index" and not index.is_symlink())
        expected = evaluate.code_index.index(evaluate.CASES[name], versions.pop().removeprefix("index-"))
        require(evaluate.digest(read(index)) == evaluate.digest(expected))
    elif index.exists() or index.is_symlink():
        raise ValueError("Снимок не указан в условиях прогона")
    row["status"] = args.status
    if args.measurement:
        data = read(args.measurement)
        stats = measurement(row, data)
        plan = read(folder / "logs/sessions.json")
        expected = {key: data[key] for key in ("schema_version", "run_id", "client", "format", "parents")}
        if evaluate.digest(plan) != evaluate.digest(expected):
            raise ValueError("План участников изменился. Повторите измерение")
        row.update(stats)
    if args.status == "assessed":
        answer = folder / "answer.json" if name == "code-index" else None
        check = evaluate.case_record(root, number, name, "grade", folder / "work",
                                     row.get("git_state_hash"), answer)
        observed = check["observed"]
        case = evaluate.CASES[name]
        if args.evidence:
            extra = read(args.evidence)
            if (not isinstance(extra, dict) or extra.keys() & observed.keys()
                    or not extra.keys() <= case["expected"].keys() | {"route"}):
                raise ValueError("Нельзя заменять автоматическую проверку или добавлять посторонние поля")
            observed.update(extra)
        missing = case["expected"].keys() - observed.keys()
        if missing:
            raise ValueError("Нужна независимая оценка --evidence для полей " + ", ".join(sorted(missing)))
        row["observed"] = observed
        row["verification"] = dict(evaluate.verdict(row), passed=evaluate.passed(row))
    elif args.evidence:
        raise ValueError("Оценка применима только к завершённому заданию")
    if args.duration is not None:
        if not math.isfinite(args.duration) or args.duration < 0:
            raise ValueError("Проверьте длительность")
        row["duration"] = args.duration
    return row


def main():
    parser = argparse.ArgumentParser(description="Подготовка и оценка одной попытки без запуска модели")
    commands = parser.add_subparsers(dest="action", required=True)
    vocab = commands.add_parser("check-skills", help="Сверить список навыков с JSON Schema снимка")
    vocab.add_argument("--schema", type=Path, required=True)
    start = commands.add_parser("prepare")
    end = commands.add_parser("finish")
    for cmd in (start, end):
        cmd.add_argument("--directory", type=Path, required=True, help="Каталог отдельной попытки")
        cmd.add_argument("--root", type=Path, default=ROOT)
    start.add_argument("--case", choices=sorted(evaluate.PREPARABLE), required=True)
    start.add_argument("--profile", type=int, required=True)
    for attr in ("experiment", "variant", "trial", "model", "limits"):
        start.add_argument("--" + attr, required=True)
    start.add_argument("--client", choices=("codex", "claude"), required=True)
    start.add_argument("--format", choices=("native", "events"), default="native")
    start.add_argument("--tool", action="append", default=[])
    start.add_argument("--index", choices=("v1", "v2"))
    source = end.add_mutually_exclusive_group(required=True)
    source.add_argument("--measurement", type=Path)
    source.add_argument("--unmeasured", action="store_true", help="Нет данных о расходе")
    end.add_argument("--status", choices=("assessed", "blocked", "failed", "interrupted"), default="assessed")
    end.add_argument("--evidence", type=Path)
    end.add_argument("--duration", type=float, help="Секунды от начала этой попытки до проверки или остановки")
    args = parser.parse_args()
    try:
        if args.action == "check-skills":
            result = check_skills(read(args.schema))
        else:
            result = prepare(args) if args.action == "prepare" else finish(args)
        print(json.dumps(result, ensure_ascii=False, allow_nan=False))
    except (OSError, KeyError, TypeError, ValueError, RecursionError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
