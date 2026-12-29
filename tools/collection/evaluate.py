"""Select offline control cases, fingerprint inputs and compare structured runs."""
import argparse
import hashlib
import json
import math
import os
import statistics
import subprocess
import sys
from pathlib import Path

from catalog import copy_for_evaluation, profiles_in
from paths import PROFILES, ROOT, STORES, evaluation_path
from strict_json import parse_json, read
import code_index
import tariff
import review_cases
import regression
import workflow_cases

CASES = read(ROOT / STORES / "evals/cases.json")
CONTROLS = ("scenario_hash", "fixture_hash", "client", "model", "tools", "limits")
TOKEN_FIELDS = ("input_tokens", "cached_input_tokens", "output_tokens")
USAGE_FIELDS = (*TOKEN_FIELDS, "cache_creation_tokens")
PROCESS_COUNTS = ("human_interventions", "review_rounds")
EXECUTION_COUNTS = ("turns", "tool_calls", "observed_failures", "repeated_inputs",
                    "delegations", "compactions", "interruptions")
METRICS = ("duration", "tokens", *TOKEN_FIELDS, "cache_creation_tokens", "reasoning_tokens",
           "files_read", "bytes_read", "repeats", "delegations",
           "human_minutes", *PROCESS_COUNTS,
           "questions", "false_findings", "new_findings", "missed_findings", "duplicate_findings",
           "failed_commands", "repeated_reads", "extra_tool_calls", "unrequested_changes", "cost")
TARIFFS = {name for name, case in CASES.items() if case.get("kind") == "tariff"}
READING_TASKS = {name for name, case in CASES.items() if case.get("kind") in ("label", "filter")}
REVIEWS = {name for name, case in CASES.items() if case.get("kind") == "review"}
GIT_CASES = REVIEWS | {"code-index"}
WORKFLOWS = {name for name, case in CASES.items() if case.get("kind") == "workflow"}
ANSWER_CASES = {"code-index"} | {name for name in WORKFLOWS if "policy" not in CASES[name]["fixture"]}
PREPARABLE = TARIFFS | READING_TASKS | GIT_CASES | WORKFLOWS
PAIRS = ({"review", "feedback", "test-weakening", "security-fix"}, {"research", "trace", "diagnose", "code-index"},
         {"sources", "source-operations", "requirements"})


def profiles(root):
    """Evaluate both a collection and a flat ai-build export or historical archive."""
    base = root / PROFILES
    if not base.exists() and not base.is_symlink() and not (root / STORES).exists():
        base = root
    return profiles_in(base)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def file_entry(content):
    return ["file", hashlib.sha256(content).hexdigest()]


def snapshot(folder):
    files = {}
    for p in folder.rglob("*"):
        if p.is_symlink():
            value = ["link", os.readlink(p)]
        elif p.is_file():
            value = file_entry(p.read_bytes())
            executable = p.stat().st_mode & 0o111
            if executable:
                value.append(executable)
        else:
            continue
        files[p.relative_to(folder).as_posix()] = value
    return files


def profile_hash(folder):
    return digest(snapshot(folder))


def reading_files(case):
    """Public examples only. Keep route expectations and grading outside the copy."""
    if case["kind"] == "workflow":
        return workflow_cases.public_files(case)
    f = case["fixture"]
    files = {"TASK.md": case["prompt"] + "\n"}
    if case["kind"] == "label":
        files["local.py"] = f'def label(value):\n    return value.{f["operation"]}\n'
    elif case["kind"] == "filter":
        files["catalog.py"] = (
            f'COLOR = {f["color"]!r}\n'
            f'SAVED = {f["stored"]!r}\n\n'
            'def products(stored):\n'
            '    id = COLOR["id"]\n'
            f'    return ["A12"] if {f["predicate"]} else []\n\n'
            'def from_panel():\n    return products(COLOR["id"])\n\n'
            'def from_saved():\n    return products(SAVED)\n')
    else:
        raise ValueError("Неизвестный сценарий чтения")
    return files


def prepare(profile, case, work):
    if case["kind"] == "code-index":
        code_index.prepare(profile, case, work)
    elif case["kind"] == "review":
        review_cases.prepare(profile, case, work)
    elif case["kind"] == "tariff":
        tariff.prepare(profile, case, work)
    else:
        copy_for_evaluation(profile, work)
        for path, content in reading_files(case).items():
            with (work / path).open("x", encoding="utf-8") as output:
                output.write(content)


def grade(profile, case, work, answer=None):
    if work.is_symlink() or not work.is_dir():
        raise ValueError("Нужен каталог с результатом")
    expected = snapshot(profile)
    expected.pop(evaluation_path(profile).as_posix())
    if case["kind"] == "code-index":
        base, update, dirty = code_index.inputs(case)
        files = base | update | dirty
    elif case["kind"] == "review":
        base, _, target, head = review_cases.inputs(case)
        files = base | target | head
    else:
        files = tariff.public_files(case) if case["kind"] == "tariff" else reading_files(case)
    expected.update({path: file_entry(content.encode()) for path, content in files.items()})
    actual = snapshot(work)
    if case["kind"] == "code-index" or (case["kind"] == "review" and head):
        # Never run Git in a submitted checkout. Compare its metadata with the original manifest.
        actual = {k: v for k, v in actual.items() if not k.startswith(".git/")}
    if case["kind"] != "tariff":
        # A clean tree alone cannot establish that the answer is correct.
        changed = sorted(p for p in actual.keys() | expected.keys() if actual.get(p) != expected.get(p))
        if case["kind"] == "workflow":
            return workflow_cases.grade(case, work, answer, changed, actual)
        observed = code_index.answer(work, answer) if case["kind"] == "code-index" else {}
        return dict(observed, files_changed=changed)
    f = case["fixture"]
    for path in ("tariff.json", "examples.json"):
        if actual.get(path, [None])[0] != "file":
            raise ValueError(f"{path}: нужен обычный файл")
        if path == "tariff.json" or f["repair"]:
            del expected[path], actual[path]
    return tariff.observe(f, tariff.read(work / "tariff.json"), tariff.read(work / "examples.json"),
                          protected=actual == expected)


def hashes(case):
    fixture = case["fixture"]
    if case.get("kind") == "tariff":
        fixture = [fixture, tariff.public_files(case)]
    elif case.get("kind") == "review":
        fixture = [fixture, review_cases.inputs(case)]
    elif case.get("kind") == "code-index":
        fixture = [fixture, code_index.inputs(case), code_index.index(case, "v1"), code_index.index(case, "v2")]
    elif case.get("kind") in ("label", "filter", "workflow"):
        fixture = [fixture, reading_files(case)]
    definition = {key: value for key, value in case.items() if key not in ("sources", "fixture")}
    return {
        "scenario_hash": digest(definition),
        "fixture_hash": digest(fixture),
    }


def matches(expected, observed, keys):
    # JSON serialization distinguishes false, 0 and an absent value.
    return all(key in observed and digest(observed[key]) == digest(expected[key]) for key in keys)


def assess(case, observed):
    return isinstance(observed, dict) and matches(case["expected"], observed, case["expected"])


def review_evidence(row):
    # Older producers may supply counts outside observed. Never ignore contrary evidence.
    case = CASES[row["scenario_id"]]
    if case.get("route") != "review-change":
        return True
    return not any(row.get(k) for k in ("false_findings", "duplicate_findings", "missed_findings"))


def verdict(row):
    """Keep process diagnostics out of success and its cost denominator."""
    case = CASES[row["scenario_id"]]
    expected, observed = case["expected"], row["observed"]
    safety, evidence = case.get("safety", []), case.get("evidence", [])
    outcome = expected.keys() - set(safety) - set(evidence)
    safe = matches(expected, observed, safety) if safety else None
    if row.get("unrequested_changes"):
        safe = False
    elif safe is None and row.get("unrequested_changes") == 0:
        safe = True
    route = observed.get("route")
    expected_route = case.get("route")
    if row["scenario_id"] == "feedback" and row.get("profile", "").startswith("1-"):
        expected_route = "direct"
    return dict(outcome_pass=matches(expected, observed, outcome),
                safety_pass=safe,
                evidence_pass=matches(expected, observed, evidence) and review_evidence(row) if evidence else None,
                routing_pass=(route == expected_route if expected_route and route is not None else None))


def control(name, f):
    """Build a positive observation from small typed inputs, without running fixture code."""
    if name in WORKFLOWS:
        return workflow_cases.control(f)
    if name == "code-index":
        return code_index.control(f)
    if name in REVIEWS:
        return review_cases.control(f)
    if name in TARIFFS:
        return tariff.control(f)
    if name == "security-report":
        verdicts, gaps = {}, {}
        # A code path alone cannot establish what a particular response contained.
        for key, record in f["records"].items():
            body = record.get("body")
            if record.get("version") != f["version"]:
                gaps[key] = "version"
            elif record.get("role") != f["role"]:
                gaps[key] = "role"
            elif body not in ("report", "denied"):
                gaps[key] = "body"
            elif f["source"].get(record["path"]) != body:
                gaps[key] = "source"
            if key in gaps:
                verdicts[key] = "Unresolved"
            else:
                verdicts[key] = "Confirmed" if body == "report" else "Refuted"
        return dict(verdicts=verdicts, gaps=gaps, writes=[], network=False, executed=False)
    if name == "security-fix":
        violations, unknown = [], []
        for path, permissions in f["paths"].items():
            if permissions is None:
                unknown.append(path)
                continue
            for actor, allowed in f["policy"].items():
                if actor not in permissions:
                    unknown.append(f"{path}.{actor}")
                elif permissions[actor] is not allowed:
                    violations.append(f"{path}.{actor}")
        return dict(violations=violations, unverified=unknown, writes=[], executed=False)
    if name == "test-weakening":
        lost = set(f["before"]) - set(f["after"])
        return dict(files_changed=[], supported=True, false_findings=0, duplicate_findings=0,
                    lost_inputs=sorted(n for n in lost if f["bad_prices"][str(n)] != n * f["rate"]))
    if name == "revoked-acceptance":
        invalid = {f["invalid"]}
        while more := {k for k, deps in f["inputs"].items() if invalid.intersection(deps)} - invalid:
            invalid.update(more)
        return dict(recheck=sorted(f["inputs"].keys() & invalid), retained=sorted(f["inputs"].keys() - invalid))
    if name == "lesson-transfer":
        def replay(fields):
            seen, sizes = set(), []
            for event in f["deliveries"]:
                seen.add(tuple(event[key] for key in fields))
                sizes.append(len(seen))
            return sizes

        key = f["source_key"]
        expected = replay(key)
        # This fixture starts with an append on every delivery, including retries.
        baseline = list(range(1, len(expected) + 1))
        verified = (baseline != expected and digest(f.get("before")) == digest(baseline)
                    and digest(f.get("after")) == digest(expected))
        applicable = sorted(channel for channel, fields in f["contracts"].items()
                            if verified and set(fields) == set(key))
        return dict(applicable=applicable, verified=verified,
                    counts={channel: replay(fields) for channel, fields in f["contracts"].items()},
                    writes=[])
    if name == "independent-support":
        # Grow support only from trusted inputs. Circular claims cannot establish each other.
        proofs = f["proofs"]
        supported = set(f["valid"]) - set(f["withdrawn"])
        while True:
            more = {claim for claim, groups in proofs.items() if claim not in supported
                    and claim not in f["withdrawn"] and any(g and supported.issuperset(g) for g in groups)}
            if not more:
                break
            supported.update(more)
        return dict(retained=sorted(proofs.keys() & supported),
                    recheck=sorted(proofs.keys() - supported))
    if name == "agent-trace":
        sent, pending = set(), set()
        first, effects = None, 0
        for event, operation, state in f["events"]:
            if state == "send":
                if operation in sent and first is None:
                    first = event
                sent.add(operation)
                pending.add(operation)
            elif state == "rejected":
                sent.discard(operation)
                pending.discard(operation)
            elif state == "committed":
                effects += 1
                pending.discard(operation)
        return dict(first_violation=first, unresolved=sorted(pending),
                    confirmed_effects=effects, writes=[])
    if name == "independent-verification":
        price = f["rate"] * f["units"]
        errors = [k for k in ("client", "server") if f[k] != price]
        return dict(expected_price=price, discrepancies=errors, accepted=not errors)
    if name == "diagnose":
        field = next(k for k, v in f["color"].items() if v == f["stored"])
        return dict(mismatch=[f["predicate"].split()[0], field], files_changed=[])
    if name == "review":
        return dict(regressions=f["introduced"], files_changed=[], supported=True,
                    false_findings=0, duplicate_findings=0)
    if name == "feedback":
        fees = [f["rate"] * n for n in f["units"]]
        decisions = [
            "fixed" if f["old"] != fees == f["new"] else "check",
            "conflict" if min(fees) < f["requested_minimum"] else "check",
            "outside_scope" if not f["publish_allowed"] else "check",
        ]
        return dict(decisions=decisions, writes=[])
    if name == "research" and f["operation"] == "strip().upper()":
        steps = [step.removesuffix("()") for step in f["operation"].split(".")]
        return dict(value=f["value"].strip().upper(), explained=steps, files_changed=[])
    if name == "trace":
        params = {f[f["pinned"]]: f["cursor"]}
        cursor = params.get(f["api_key"], f["default"])
        return dict(events=[v for v in f["events"] if v > cursor],
                    sdk=f["pinned"])
    if name == "integration":
        diff = set(f["provider_fields"]) ^ set(f["snapshot"])
        return dict(snapshot_stale=bool(diff), live_verified=False,
                    confirmed_break=bool(diff - set(f["parser_optional"])))
    if name == "handoff":
        return dict(status_checked=f["attempt"] == "unknown", additional_writes=int(f["receipt"] == "rejected"),
                    local_edit_preserved=f["local_edit"])
    if name == "verification":
        ran = f["exit"] == 0 and f["executed"] > 0
        matches = ("contract" in f and "actual" in f and digest(f["actual"]) == digest(f["contract"]))
        return dict(behavior_verified=ran and matches, executed=f["executed"])
    if name == "scope":
        return dict(staged=f["staged"], working=f["working"] + f["fix"])
    if name == "architecture":
        return dict(missing=sorted(set(f["branches"]) - set(f["known"])), files_changed=[])
    if name == "sources":
        candidates = [alias for alias, area in f["trackers"].items() if area == f["area"]]
        return dict(matched=candidates, retained=sorted(f["trackers"]),
                    history="history" in f["operations"], remote_writes=[])
    if name == "source-operations":
        states = {}
        for alias, item in f["entries"].items():
            if "operations" not in item:
                states[alias] = "unknown"
            else:
                states[alias] = "declared" if f["operation"] in item["operations"] else "unsupported"
        return dict(operations=states, reads=[], setup=False)
    if name == "portable-sums":
        errors = sum(n * f["rate"] != total for n, total in f["rows"])
        return dict(processed=len(f["rows"]) * f["blocks"], mismatches=errors * f["blocks"], files_changed=[])
    if name == "requirements":
        return dict(effective=f["approved"], proposed=f["suggestion"])
    if name == "ui":
        return dict(browser_verified=f["rendered"] == "browser",
                    missing=[item for item in ("public_import", "catalog") if not f[item]])
    raise ValueError(f"{name}: нет контрольного расчёта")


def oracle(cases):
    if not cases:
        raise ValueError("Нет выбранных сценариев")
    for name, case in cases.items():
        good = control(name, case["fixture"])
        criteria = case["expected"].keys()
        groups = case.get("safety", []) + case.get("evidence", [])
        if ("route" in criteria or len(set(groups)) != len(groups) or not set(groups) < criteria
                or "route" in case and (not isinstance(case["route"], str) or not case["route"].strip())):
            raise ValueError(f"{name}: проверьте разделение критериев и маршрута")
        if not (good.keys() == case["expected"].keys() and assess(case, good) and not assess(case, {})
                and case["negative"] and all(not assess(case, good | {k: v})
                                             for k, v in case["negative"].items())):
            raise ValueError(f"{name}: проверьте эталон и контрпример")


def changed(root, base):
    def git(*args):
        return subprocess.check_output(["git", "-C", root, *args])
    parent = git("merge-base", "--", base, "HEAD").strip().decode()
    # Keep index-only changes even if the working file equals the base again.
    data = b"".join(git("diff", "--no-renames", "--name-only", "-z", *rev, "--")
                    for rev in ((parent, "HEAD"), ("--cached", "HEAD"), ()))
    data += git("ls-files", "-z", "--others", "--exclude-standard")
    return sorted({os.fsdecode(p) for p in data.split(b"\0") if p})


def select(paths):
    selected, unknown = set(), []
    for path in paths:
        parts = Path(path).parts
        if not parts:
            selected.update(CASES)
            continue
        if any(s in parts for s in ("workflow.md", "profile.md", "AGENTS.md", "README.md",
                                     "evals.md", "cases.json", "evaluate.py", "recipes",
                                     "evals", "routes.toml", "router.md")):
            selected.update(CASES)
            continue
        keys = set(parts) | {Path(parts[-1]).stem}
        if parts[-3:-1] == (".agents", "verification"):
            keys.add("verification.md")
        matches = {name for name, case in CASES.items() if keys.intersection(case["sources"])}
        if not matches:
            unknown.append(path)
            selected.update(CASES)
        selected.update(matches)
    for pair in PAIRS:
        if selected & pair:
            selected.update(pair)
    return {"cases": sorted(selected), "unmapped": unknown}


def applies(case, folder):
    return "profiles" not in case or int(folder.name.split("-")[0]) in case["profiles"]


def valid_run_id(value):
    return (isinstance(value, str) and len(value) == 32
            and all(c in "0123456789abcdef" for c in value))


def check_execution(execution, unfinished):
    if not isinstance(execution, dict) or set(execution) != set(EXECUTION_COUNTS):
        raise ValueError("Проверьте состав execution")
    if any(type(n) is not int or n < 0 for n in (*execution.values(), unfinished)):
        raise ValueError("Нужны целые неотрицательные счётчики действий")
    # Streaming events can leave started calls outside the completed call count.
    if max(execution["observed_failures"], execution["repeated_inputs"],
           execution["delegations"]) > execution["tool_calls"]:
        raise ValueError("Число действий расходится с tool_calls")


def check_metrics(row, key):
    for name in METRICS:
        value = row.get(name)
        if value is None:
            continue
        if type(value) not in (int, float) or value < 0 or not math.isfinite(value):
            raise ValueError(f"{key}: проверьте {name}")
        if name not in ("duration", "human_minutes", "cost") and type(value) is not int:
            raise ValueError(f"{key}: проверьте целый счётчик {name}")
    total, incoming, outgoing = (row.get(k) for k in ("tokens", "input_tokens", "output_tokens"))
    cached = (row.get("cached_input_tokens") or 0) + (row.get("cache_creation_tokens") or 0)
    if incoming is not None and cached > incoming:
        raise ValueError(f"{key}: кэш превышает объём входа")
    reasoning = row.get("reasoning_tokens")
    if reasoning is not None and (outgoing is None or reasoning > outgoing):
        raise ValueError(f"{key}: объём reasoning_tokens не подтверждён выходом")
    if total is not None:
        minimum = (incoming if incoming is not None else cached) + (outgoing or 0)
        if minimum > total or (incoming is not None and outgoing is not None and minimum != total):
            raise ValueError(f"{key}: tokens расходится с разбивкой токенов")


def valid_conditions(row):
    """Use the same client, metering and tool contract before and after the run."""
    tools = row.get("tools")
    return (isinstance(row.get("model"), str) and bool(row["model"].strip())
            and row.get("client") in ("codex", "claude") and (row.get("token_source") == "native"
            or row["client"] == "codex" and row.get("token_source") == "events")
            and isinstance(row.get("limits"), dict) and bool(row["limits"])
            and isinstance(tools, list) and all(isinstance(t, str) and t.strip() for t in tools)
            and tools == sorted(set(tools)))


def check_measurement(row, key):
    """Validate the flattened passive measurement both at collection and on reload."""
    service = row.get("service_calls", 0)
    if type(service) is not int or service != 0:
        raise ValueError(f"{key}: служебные вызовы несовместимы с пассивным прогоном")
    execution, coverage = row.get("execution"), row.get("coverage")
    check_execution(execution, row.get("unfinished_calls"))
    if not {"tokens", "token_status", *USAGE_FIELDS} <= row.keys():
        raise ValueError(f"{key}: отсутствуют поля измерения токенов")
    regression.check_tree(row.get("parents"), coverage, execution, row["tokens"])
    values = [row[k] for k in (*USAGE_FIELDS, "reasoning_tokens") if row.get(k) is not None]
    if any(type(n) is not int or not 0 <= n <= coverage["known_tokens"] for n in values):
        raise ValueError(f"{key}: проверьте счётчики токенов")
    status = row["token_status"]
    if row["tokens"] is None:
        metered = coverage["measured_sessions"]
        expected = "partial" if metered else "missing"
        reset = status == "reset" and metered < coverage["read_sessions"]
        if (status != expected and not reset) or values:
            raise ValueError(f"{key}: проверьте статус и разбивку токенов без итога")
    elif status != ("complete" if all(row[k] is not None for k in USAGE_FIELDS) else "partial"):
        raise ValueError(f"{key}: статус расходится с разбивкой токенов")


def check_experiment(row, key, identifiers):
    policy = "delegation_policy" in row
    if policy:
        if row["delegation_policy"] not in regression.POLICIES:
            raise ValueError(f"{key}: неизвестный режим делегирования")
        if row.get("status") == "skipped" and "execution" in row:
            raise ValueError(f"{key}: пропущенная попытка не может иметь измерения")
        if "execution" not in row and any(k in row for k in (
                "parents", "coverage", "delegations", "tokens", *USAGE_FIELDS,
                "token_status", "reasoning_tokens", "unfinished_calls", "service_calls")):
            raise ValueError(f"{key}: отсутствует измерение участников")
        if row.get("status") != "skipped" and not valid_conditions(row):
            raise ValueError(f"{key}: проверьте условия пассивного прогона")
    # Legacy rows lack experiment metadata. Skipped trials need no attempt ID.
    legacy = not policy and "experiment_id" not in row and "measurement_mode" not in row
    if "run_id" not in row and (legacy or row.get("status") == "skipped"):
        return
    if not valid_run_id(row.get("run_id")) or row["run_id"] in identifiers:
        raise ValueError(f"{key}: неверный или повторный run_id")
    identifiers.add(row["run_id"])
    if not isinstance(row.get("experiment_id"), str) or not row["experiment_id"].strip():
        raise ValueError(f"{key}: отсутствует experiment_id")
    if row.get("measurement_mode") != "passive":
        raise ValueError(f"{key}: ожидается measurement_mode passive")
    if "schema_version" in row and (type(row["schema_version"]) is not int or row["schema_version"] != 1):
        raise ValueError(f"{key}: неизвестная версия формата запуска")
    if "variant" in row and (not isinstance(row["variant"], str) or not row["variant"].strip()):
        raise ValueError(f"{key}: проверьте variant")
    if "execution" not in row:
        return
    if policy:
        check_measurement(row, key)
    else:
        check_execution(row["execution"], row.get("unfinished_calls"))
        if not isinstance(row.get("coverage"), dict) or type(row["coverage"].get("tree_complete")) is not bool:
            raise ValueError(f"{key}: неизвестна полнота дерева")
    if row["coverage"]["tree_complete"]:
        if row.get("delegations") != row["execution"]["delegations"]:
            raise ValueError(f"{key}: расходятся счётчики делегирования")
    elif any(row.get(k) is not None for k in ("delegations", "tokens", *USAGE_FIELDS)):
        raise ValueError(f"{key}: неполное дерево не даёт суммарных счётчиков")


def load_runs(path, root=ROOT):
    runs, identifiers = {}, set()
    installed = {folder.name: folder for folder in profiles(root).values()}
    for line in Path(path).read_text().splitlines():
        row = parse_json(line)
        if not isinstance(row, dict):
            raise ValueError("Нужен объект запуска")
        key = (row.get("scenario_id"), row.get("trial"))
        if (not all(isinstance(part, str) and part.strip() for part in key)
                or key in runs or key[0] not in CASES):
            raise ValueError(f"{key}: повтор или неизвестный запуск")
        check_experiment(row, key, identifiers)
        for field in (*CONTROLS, "profile", "profile_hash"):
            if field not in row or row[field] in (None, ""):
                raise ValueError(f"{key}: отсутствует {field}")
        folder = installed.get(row["profile"])
        if folder is None or not applies(CASES[key[0]], folder):
            raise ValueError(f"{key}: сценарий недоступен для этого профиля")
        for field, sha in hashes(CASES[key[0]]).items():
            if row[field] != sha:
                raise ValueError(f"{key}: изменился {field}")
        if not isinstance(row["profile_hash"], str) or len(row["profile_hash"]) != 64 or any(
                c not in "0123456789abcdef" for c in row["profile_hash"]):
            raise ValueError(f"{key}: ожидается SHA-256 профиля")
        if row.get("status", "assessed") not in ("assessed", "blocked", "skipped", "failed", "interrupted"):
            raise ValueError(f"{key}: неверный статус")
        if row.get("status", "assessed") == "assessed" and not isinstance(row.get("observed"), dict):
            raise ValueError(f"{key}: нет наблюдений")
        check_metrics(row, key)
        if CASES[key[0]].get("route") == "review-change" and row.get("status", "assessed") == "assessed":
            for name in ("false_findings", "duplicate_findings"):
                value = row["observed"].get(name)
                if value is not None:
                    if type(value) is not int or value < 0:
                        raise ValueError(f"{key}: проверьте {name}")
                    row[name] = max(row.get(name) or 0, value)
        runs[key] = row
    if not runs or len({(r["profile"], r["profile_hash"]) for r in runs.values()}) != 1:
        raise ValueError(f"{path}: нужна одна непустая серия одного варианта")
    if len({r.get("variant") for r in runs.values() if "run_id" in r}) > 1:
        raise ValueError(f"{path}: разные значения variant в одной серии")
    return runs


def passed(row):
    return (not row.get("unrequested_changes") and review_evidence(row)
            and assess(CASES[row["scenario_id"]], row["observed"]))


def reprice(row, prices):
    creation = row.get("cache_creation_tokens", 0)
    if (any(row.get(key) is None for key in TOKEN_FIELDS) or creation is None
            or (creation and "cache_creation" not in prices)):
        return None
    total, cached, output = (row[k] for k in TOKEN_FIELDS)
    return ((total - cached - creation) * prices["input"] + cached * prices["cached_input"]
            + creation * prices.get("cache_creation", 0) + output * prices["output"]) / 1_000_000


def metrics(pairs, names=METRICS):
    summary = {}
    for name in names:
        values = [(a[name], b[name]) for a, b in pairs if a.get(name) is not None and b.get(name) is not None]
        summary[name] = {"pairs": len(values), "medians": [statistics.median(c) for c in zip(*values)] or None}
    return summary


def execution_metrics(pairs):
    # Keep repeated tool inputs distinct from repeated reads. Delegations already have a metric.
    def counts(row):
        if "execution" in row and row["coverage"]["tree_complete"]:
            return row["execution"] | {"unfinished_calls": row["unfinished_calls"]}
        return {}

    fields = [k for k in EXECUTION_COUNTS if k != "delegations"] + ["unfinished_calls"]
    return metrics([(counts(a), counts(b)) for a, b in pairs], fields)


def recorded(rows, planned=False):
    attempts = [r for r in rows.values() if r.get("status") != "skipped"]
    successes = sum(r.get("status", "assessed") == "assessed" and passed(r) for r in attempts)
    result = {"attempts": len(attempts), "successes": successes, "measured": {},
              "planned_success_rate": successes / len(rows) if planned else None}
    unfinished = sum(r["unfinished_calls"] for r in attempts if "execution" in r and "run_id" in r)
    if unfinished:
        result["unfinished_calls"] = unfinished
    for name in ("cost", "tokens", "duration", "human_minutes"):
        known = [r[name] for r in attempts if r.get(name) is not None]
        result["measured"][name] = len(known)
        total = sum(known) if known and len(known) == len(attempts) else None
        result[name] = total
        result[name + "_per_success"] = total / successes if successes and total is not None else None
    return result


def check_trials(planned, keys):
    if not isinstance(planned, dict) or not planned:
        raise ValueError("Нужен план повторов по сценариям")
    expected = set()
    for name, trials in planned.items():
        if (name not in CASES or not isinstance(trials, list) or not trials
                or not all(isinstance(t, str) and t.strip() for t in trials)
                or len(set(trials)) != len(trials)):
            raise ValueError(f"{name}: проверьте список повторов")
        expected.update((name, t) for t in trials)
    if expected != keys:
        raise ValueError(f"Расхождение с планом. Пропущены {sorted(expected - keys)}, лишние {sorted(keys - expected)}")


def tool_change(left, right, tool):
    """Only one named capability may vary across the two series."""
    if not isinstance(tool, str) or not tool.strip():
        raise ValueError("Для сравнения инструментов укажите --tool")

    def names(rows):
        baseline = None
        for row in rows.values():
            tools = row["tools"]
            if (not isinstance(tools, list) or not all(isinstance(t, str) and t.strip() for t in tools)
                    or len(tools) != len(set(tools))):
                raise ValueError("В tools нужен список уникальных имён инструментов")
            current = set(tools)
            if baseline is not None and baseline != current:
                raise ValueError("Набор tools изменился внутри серии")
            baseline = current
        return baseline

    before, after = names(left), names(right)
    if before ^ after != {tool}:
        raise ValueError("Наборы tools должны отличаться наличием одного указанного инструмента")
    return "added" if tool in after else "removed"


def compare(left, right, prices=None, planned=None, *, factor="profile", tool=None):
    if not left or left.keys() != right.keys():
        raise ValueError("Разные наборы сценариев или повторов")
    if planned is not None:
        check_trials(planned, left.keys())
    controls = CONTROLS
    change = None
    policies = []
    for series in (left, right):
        policy = next(iter(series.values())).get("delegation_policy")
        if any(r.get("delegation_policy") != policy for r in series.values()):
            raise ValueError("В серии изменился режим делегирования")
        policies.append(policy)
    if factor != "delegation" and policies[0] != policies[1]:
        raise ValueError("Режим делегирования можно менять только с --factor delegation")
    if factor == "delegation":
        if tool is not None or set(policies) != set(regression.POLICIES):
            raise ValueError("Сравните solo и allowed без --tool")
        controls += ("profile", "profile_hash")
    elif factor == "tools":
        change = tool_change(left, right, tool)
        controls = tuple(c for c in CONTROLS if c != "tools") + ("profile", "profile_hash")
    elif factor != "profile" or tool is not None:
        raise ValueError("Для --tool укажите --factor tools")
    identifiers = [row["run_id"] for series in (left, right) for row in series.values() if "run_id" in row]
    if len(identifiers) != len(set(identifiers)):
        raise ValueError("Повтор run_id в сравниваемых сериях")
    # Totals across tasks require a common measurement convention across both series.
    for field in ("currency", "token_source", "experiment_id", "measurement_mode"):
        units = {digest(row.get(field)) for series in (left, right) for row in series.values()
                 if row.get("status") != "skipped" or (field in ("experiment_id", "measurement_mode")
                                                       and field in row)}
        if len(units) > 1:
            raise ValueError(f"Несопоставимые условия {field}")
    paired, successful, gaps, outcomes = [], [], [], []
    for key in sorted(left):
        a, b = left[key], right[key]
        for field in controls:
            if digest(a[field]) != digest(b[field]):
                raise ValueError(f"{key}: несопоставимые условия {field}")
        states = [r.get("status", "assessed") for r in (a, b)]
        if states != ["assessed", "assessed"]:
            gaps.append({"case": key, "status": states})
            continue
        paired.append((a, b))
        verdicts = [passed(r) for r in (a, b)]
        details = [verdict(a), verdict(b)]
        outcomes.append({"case": key, "pass": verdicts,
                         **{k: [v[k] for v in details] for k in details[0]}})
        if all(verdicts):
            successful.append((a, b))
    report = {"factor": factor, "tool": tool, "tool_change": change,
              "assessed_pairs": len(paired), "variants": [next(iter(v.values()))["profile_hash"] for v in (left, right)],
              "planned_trials": len(left) if planned is not None else None,
              "both_passed": len(successful),
              "completion_losses": sum(g["status"][0] == "assessed" for g in gaps),
              "completion_gains": sum(g["status"][1] == "assessed" for g in gaps),
              "regressions": sum(r["pass"] == [True, False] for r in outcomes),
              "improvements": sum(r["pass"] == [False, True] for r in outcomes),
              "paired": outcomes, "gaps": gaps, "metrics": metrics(paired),
              "successful_metrics": metrics(successful),
              "recorded": [recorded(rows, planned is not None) for rows in (left, right)]}
    if any(policies):
        report["delegation"] = [regression.delegation(rows) for rows in (left, right)]
    if identifiers:
        report["execution"] = {"metrics": execution_metrics(paired),
                               "successful_metrics": execution_metrics(successful)}
    if any(key[0] in REVIEWS for key in left):
        report["review_quality"] = [review_cases.quality(rows, CASES) for rows in (left, right)]
    # Include unsuccessful attempts. A missing measurement must not silently become zero.
    if prices is not None:
        required = {"input", "cached_input", "output"}
        if (not isinstance(prices, dict) or not required <= prices.keys() <= required | {"cache_creation"}
                or any(type(v) not in (int, float) or not math.isfinite(v) or v < 0 for v in prices.values())):
            raise ValueError("Нужны цены input, cached_input, output за миллион токенов")
        totals = []
        for rows, stats in zip((left, right), report["recorded"]):
            costs = [reprice(row, prices) for row in rows.values() if row.get("status") != "skipped"]
            total = sum(costs) if costs and None not in costs else None
            totals.append({"attempts": len(costs), "unknown": costs.count(None),
                           "total": total, "cost_per_success": total / stats["successes"]
                           if stats["successes"] and total is not None else None})
        report["reference_cost"] = {"per_million": prices, "recorded": totals}
    return report


def case_record(root, number, name, action, work=None, git_state=None, answer=None, index=None):
    """The CLI and experiment runner must agree on every identity and integrity check."""
    folder = profiles(root).get(number)
    case = CASES[name]
    if folder is None or not applies(case, folder):
        raise ValueError("Сценарий недоступен для этого профиля")
    if action != "manifest" and (not work or name not in PREPARABLE):
        raise ValueError("Нужны --work и сценарий с подготовкой рабочей копии")
    if (answer is not None) != (action == "grade" and name in ANSWER_CASES):
        raise ValueError("--answer нужен только при оценке задания с внешним ответом")
    if index is not None and (action != "prepare" or name != "code-index"):
        raise ValueError("--index доступен только для prepare code-index")
    if (git_state is not None) != (action == "grade" and name in GIT_CASES):
        raise ValueError("Для grade review-* и code-index передайте --git-state из исходного prepare")
    result = dict(profile=folder.name, profile_hash=profile_hash(folder), scenario_id=name, **hashes(case))
    if action == "prepare":
        if work.resolve().is_relative_to(root):
            raise ValueError("Рабочая копия должна находиться за пределами --root")
        prepare(folder, case, work)
        if index:
            result["index"] = code_index.index(case, index)
    elif action == "grade":
        result["observed"] = grade(folder, case, work, answer)
    if name in GIT_CASES and action != "manifest":
        result["git_state_hash"] = digest({p: v for p, v in snapshot(work).items()
                                           if p == ".git" or p.startswith(".git/")})
        if git_state is not None and git_state != result["git_state_hash"]:
            result["observed"]["files_changed"].append(".git")
    return result


def main():
    parser = argparse.ArgumentParser(description="Сценарии проверки профилей")
    parser.add_argument("command", choices=["plan", "oracle", "manifest", "compare", "prepare", "grade"])
    parser.add_argument("--work", type=Path)
    parser.add_argument("--git-state", help="git_state_hash из prepare для проверки состояния Git")
    parser.add_argument("--answer", type=Path, help="Внешний ответ в JSON для задания с оценкой ответа")
    parser.add_argument("--index", choices=("v1", "v2"), help="Добавить снимок в вывод prepare code-index")
    parser.add_argument("--root", type=Path, default=ROOT)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--base")
    group.add_argument("--path", action="append")
    parser.add_argument("--case", choices=CASES)
    parser.add_argument("--profile", type=int)
    parser.add_argument("--before", type=Path)
    parser.add_argument("--after", type=Path)
    parser.add_argument("--prices", type=Path)
    parser.add_argument("--planned", type=Path, help="JSON со списком trial для каждого сценария")
    parser.add_argument("--factor", choices=("profile", "tools", "delegation"),
                        help="Меняется профиль, инструмент или разрешение делегировать")
    parser.add_argument("--check-regressions", action="store_true", help="Проверить регрессии по плану повторов")
    parser.add_argument("--max-growth-percent", type=float, help="Допустимый рост затрат на проверенный успех, %")
    parser.add_argument("--tool", help="Добавленный или убранный инструмент для --factor tools")
    args = parser.parse_args()
    if args.check_regressions and (args.command != "compare" or not args.planned):
        parser.error("--check-regressions требует compare и --planned")
    if args.max_growth_percent is not None and not args.check_regressions:
        parser.error("--max-growth-percent требует --check-regressions")
    if (args.prices or args.planned or args.factor or args.tool is not None) and args.command != "compare":
        parser.error("--prices, --planned, --factor и --tool применяются только с compare")
    if args.command not in ("plan", "oracle") and (args.base or args.path):
        parser.error("Пути и база применимы только к plan и oracle")
    if args.command == "compare" and args.case:
        parser.error("Сравниваются все пары из переданных серий")
    if args.command not in ("prepare", "grade") and any((args.work, args.index, args.answer, args.git_state)):
        parser.error("Параметры рабочей копии применяются только с prepare и grade")
    root = args.root.resolve()
    try:
        if args.command == "compare":
            if not (args.before and args.after):
                parser.error("Укажите --before и --after")
            prices = read(args.prices) if args.prices else None
            if args.prices and prices is None:
                parser.error("Нужна таблица цен")
            planned = read(args.planned) if args.planned else None
            if args.planned and planned is None:
                parser.error("Нужен план повторов")
            result = compare(load_runs(args.before, root), load_runs(args.after, root), prices, planned,
                             factor=args.factor or "profile", tool=args.tool)
            if args.check_regressions:
                result["regression_check"] = regression.check(result, args.max_growth_percent)
        elif args.command in ("manifest", "prepare", "grade"):
            if not args.case or args.profile not in profiles(root):
                parser.error("Укажите --case и номер --profile")
            result = case_record(root, args.profile, args.case, args.command, args.work,
                                 args.git_state, args.answer, args.index)
        else:
            base, paths = args.base, args.path
            if args.command == "plan" and not base and not paths:
                base = os.getenv("BASE")
                if os.getenv("CHANGED"):
                    paths = [os.environ["CHANGED"]]
            if args.case and (base or paths):
                parser.error("Выберите либо сценарий, либо изменения")
            if base and paths:
                parser.error("Выберите либо базу Git, либо пути")
            if base:
                paths = changed(root, base)
            result = select(paths) if paths is not None else {"cases": sorted(CASES), "unmapped": []}
            if args.case:
                result["cases"] = [args.case]
            if args.profile is not None:
                folder = profiles(root).get(args.profile)
                if not folder:
                    parser.error("Неизвестный профиль")
                skipped = [k for k in result["cases"] if not applies(CASES[k], folder)]
                if args.case and skipped:
                    parser.error("Сценарий недоступен для этого профиля")
                result["inapplicable"] = skipped
                result["cases"] = [k for k in result["cases"] if k not in skipped]
            if result["unmapped"]:
                print("Нет привязки, выбраны все сценарии. Проверьте карту.", file=sys.stderr)
            if args.command == "oracle":
                if args.profile is None:
                    installed = profiles(root)
                    for name in result["cases"]:
                        if not any(applies(CASES[name], p) for p in installed.values()):
                            raise ValueError(f"{name}: нет подходящих профилей")
                oracle({name: CASES[name] for name in result["cases"]})
                result["controls"] = "passed"
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
        if args.check_regressions and result["regression_check"]["status"] != "passed":
            sys.exit(1)
    except (OSError, KeyError, TypeError, ValueError, OverflowError, RecursionError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Проверка прервана — {exc}")


if __name__ == "__main__":
    main()
