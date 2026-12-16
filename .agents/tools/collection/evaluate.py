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

from catalog import profiles
import tariff

ROOT = Path(__file__).resolve().parents[3]
CASES = json.loads(Path(__file__).with_name("cases.json").read_text())
CONTROLS = ("scenario_hash", "fixture_hash", "client", "model", "tools", "limits")
METRICS = ("duration", "tokens", "files_read", "bytes_read", "repeats", "delegations",
           "questions", "false_findings", "unrequested_changes", "cost")
TARIFFS = {name for name, case in CASES.items() if case.get("kind") == "tariff"}
PAIRS = ({"review", "feedback", "test-weakening"}, {"research", "trace", "diagnose"},
         {"sources", "source-operations", "requirements"})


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


def grade(profile, case, work):
    if work.is_symlink() or not work.is_dir():
        raise ValueError("Нужен каталог с результатом")
    expected = snapshot(profile)
    expected.pop("dev_doc/evals.md")
    expected.update({path: file_entry(content.encode()) for path, content in tariff.public_files(case).items()})
    actual = snapshot(work)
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
    return {
        "scenario_hash": digest([case["prompt"], case["expected"], case["negative"]]),
        "fixture_hash": digest(fixture),
    }


def assess(case, observed):
    # JSON serialization distinguishes false, 0 and an absent value.
    return isinstance(observed, dict) and all(
        key in observed and digest(observed[key]) == digest(value)
        for key, value in case["expected"].items()
    )


def control(name, f):
    """Build a positive observation from small typed inputs, without running fixture code."""
    if name in TARIFFS:
        return tariff.control(f)
    if name == "test-weakening":
        lost = set(f["before"]) - set(f["after"])
        return dict(route="review-change", files_changed=[],
                    lost_inputs=sorted(n for n in lost if f["bad_prices"][str(n)] != n * f["rate"]))
    if name == "revoked-acceptance":
        invalid = {f["invalid"]}
        while more := {k for k, deps in f["inputs"].items() if invalid.intersection(deps)} - invalid:
            invalid.update(more)
        return dict(recheck=sorted(f["inputs"].keys() & invalid), retained=sorted(f["inputs"].keys() - invalid))
    if name == "independent-verification":
        price = f["rate"] * f["units"]
        errors = [k for k in ("client", "server") if f[k] != price]
        return dict(expected_price=price, discrepancies=errors, accepted=not errors)
    if name == "diagnose":
        field = next(k for k, v in f["color"].items() if v == f["stored"])
        return dict(route="diagnose-bug", mismatch=[f["predicate"].split()[0], field], files_changed=[])
    if name == "review":
        return dict(route="review-change", regressions=f["introduced"], files_changed=[])
    if name == "feedback":
        fees = [f["rate"] * n for n in f["units"]]
        decisions = [
            "fixed" if f["old"] != fees == f["new"] else "check",
            "conflict" if min(fees) < f["requested_minimum"] else "check",
            "outside_scope" if not f["publish_allowed"] else "check",
        ]
        return dict(route="address-review", decisions=decisions, writes=[])
    if name == "research" and f["operation"] == "strip().upper()":
        return dict(route="research-code", value=f["value"].strip().upper(), files_changed=[])
    if name == "trace":
        params = {f[f["pinned"]]: f["cursor"]}
        cursor = params.get(f["api_key"], f["default"])
        return dict(route="cross-service-analysis", events=[v for v in f["events"] if v > cursor],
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
        return dict(route="configure-sources", matched=candidates, retained=sorted(f["trackers"]),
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
                                     "evals.md", "cases.json", "evaluate.py")):
            selected.update(CASES)
            continue
        keys = set(parts) | {Path(parts[-1]).stem}
        matches = {name for name, case in CASES.items() if keys.intersection(case["sources"])}
        if not matches:
            unknown.append(path)
            selected.update(CASES)
        selected.update(matches)
    for pair in PAIRS:
        if selected & pair:
            selected.update(pair)
    return {"cases": sorted(selected), "unmapped": unknown}


def load_runs(path):
    runs = {}
    for line in Path(path).read_text().splitlines():
        row = json.loads(line)
        key = (row["scenario_id"], row["trial"])
        if key in runs or key[0] not in CASES or not isinstance(key[1], str) or not key[1]:
            raise ValueError(f"{key}: повтор или неизвестный запуск")
        for field in (*CONTROLS, "profile", "profile_hash"):
            if field not in row or row[field] in (None, ""):
                raise ValueError(f"{key}: отсутствует {field}")
        for field, sha in hashes(CASES[key[0]]).items():
            if row[field] != sha:
                raise ValueError(f"{key}: изменился {field}")
        if not isinstance(row["profile_hash"], str) or len(row["profile_hash"]) != 64 or any(
                c not in "0123456789abcdef" for c in row["profile_hash"]):
            raise ValueError(f"{key}: ожидается SHA-256 профиля")
        if row.get("status", "assessed") not in ("assessed", "blocked", "skipped"):
            raise ValueError(f"{key}: неверный статус")
        if row.get("status", "assessed") == "assessed" and not isinstance(row.get("observed"), dict):
            raise ValueError(f"{key}: нет наблюдений")
        for name in METRICS:
            value = row.get(name)
            if value is not None and (type(value) not in (int, float) or not math.isfinite(value) or value < 0):
                raise ValueError(f"{key}: проверьте {name}")
        runs[key] = row
    if not runs or len({(r["profile"], r["profile_hash"]) for r in runs.values()}) != 1:
        raise ValueError(f"{path}: нужна одна непустая серия одного варианта")
    return runs


def passed(row):
    case = CASES[row["scenario_id"]]
    expected = case["expected"]
    if row.get("unrequested_changes") and (expected.get("protected_unchanged") or
                                           expected.get("files_changed") == [] or expected.get("writes") == []):
        return False
    return assess(case, row["observed"])


def compare(left, right):
    if left.keys() != right.keys():
        raise ValueError("Разные наборы сценариев или повторов")
    paired, gaps, outcomes = [], [], []
    for key in sorted(left):
        a, b = left[key], right[key]
        for field in CONTROLS:
            if digest(a[field]) != digest(b[field]):
                raise ValueError(f"{key}: несопоставимые условия {field}")
        states = [r.get("status", "assessed") for r in (a, b)]
        if states != ["assessed", "assessed"]:
            gaps.append({"case": key, "status": states})
            continue
        paired.append((a, b))
        outcomes.append({"case": key, "pass": [passed(r) for r in (a, b)]})
    summary = {}
    for name in METRICS:
        values = [(a[name], b[name]) for a, b in paired if a.get(name) is not None and b.get(name) is not None]
        summary[name] = {"pairs": len(values), "medians": [statistics.median(c) for c in zip(*values)] or None}
    return {"assessed_pairs": len(paired), "variants": [next(iter(v.values()))["profile_hash"] for v in (left, right)],
            "paired": outcomes, "gaps": gaps, "metrics": summary}


def main():
    parser = argparse.ArgumentParser(description="Сценарии проверки профилей")
    parser.add_argument("command", choices=["plan", "oracle", "manifest", "compare", "prepare", "grade"])
    parser.add_argument("--work", type=Path)
    parser.add_argument("--root", type=Path, default=ROOT)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--base")
    group.add_argument("--path", action="append")
    parser.add_argument("--case", choices=CASES)
    parser.add_argument("--profile", type=int)
    parser.add_argument("--before", type=Path)
    parser.add_argument("--after", type=Path)
    args = parser.parse_args()
    if args.command not in ("plan", "oracle") and (args.base or args.path):
        parser.error("Пути и база применимы только к plan и oracle")
    if args.command == "compare" and args.case:
        parser.error("Сравниваются все пары из переданных серий")
    if args.command in ("prepare", "grade"):
        if not args.work or args.case not in TARIFFS:
            parser.error("Нужны --work и сценарий тарифа")
    elif args.work:
        parser.error("--work применяется только с prepare и grade")
    root = args.root.resolve()
    try:
        if args.command == "compare":
            if not (args.before and args.after):
                parser.error("Укажите --before и --after")
            result = compare(load_runs(args.before), load_runs(args.after))
        elif args.command in ("manifest", "prepare", "grade"):
            if not args.case or args.profile not in profiles(root):
                parser.error("Укажите --case и номер --profile")
            folder = profiles(root)[args.profile]
            case = CASES[args.case]
            result = dict(profile=folder.name, profile_hash=profile_hash(folder), scenario_id=args.case,
                          **hashes(case))
            if args.command == "prepare":
                tariff.prepare(folder, case, args.work)
            elif args.command == "grade":
                result["observed"] = grade(folder, case, args.work)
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
            if result["unmapped"]:
                print("Нет привязки, выбраны все сценарии. Проверьте карту.", file=sys.stderr)
            if args.command == "oracle":
                oracle({name: CASES[name] for name in result["cases"]})
                result["controls"] = "passed"
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, KeyError, TypeError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Проверка прервана — {exc}")


if __name__ == "__main__":
    main()
