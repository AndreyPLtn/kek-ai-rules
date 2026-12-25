"""Join one passive series to optional local observations. Never read a client home."""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

import detectors
import evaluate
import experiment
from detectors import CATALOG, UNKNOWN, require
from strict_json import parse_json, read

GAPS = {
    "no_diagnosis": "нет диагностики журнала",
    "incomplete_tree": "не подтверждено дерево участников",
    "no_terminal": "не виден конец последнего хода",
    "unfinished_call": "есть незавершённый вызов",
    "interruption": "ход прерван",
    "unassessed": "нет независимой оценки задания",
}


def entries(files):
    for path in files:
        require(path.is_file() and not path.is_symlink())
        # A single pretty-printed CLI response or a JSONL batch.
        text = path.read_text(encoding="utf-8")
        require(text.strip())
        if text.lstrip().partition("\n")[0].strip() == "{":
            yield parse_json(text)
        else:
            for line in text.removesuffix("\n").split("\n"):
                yield parse_json(line)


def outcome(row):
    """The verifier owns the label. A client interruption is not a negative label."""
    if row["status"] != "assessed":
        require("verification" not in row and "observed" not in row)
        return "unknown"
    expected = evaluate.CASES[row["scenario_id"]]["expected"]
    require(expected.keys() <= row["observed"].keys())
    verification = dict(evaluate.verdict(row), passed=evaluate.passed(row))
    require(evaluate.digest(row.get("verification")) == evaluate.digest(verification))
    return "succeeded" if verification["passed"] else "failed"


def attempt(row, diag):
    run_id = row["run_id"]
    require(evaluate.valid_run_id(run_id) and evaluate.valid_conditions(row)
            and row["schema_version"] == 1 and row["variant"].strip())
    if "execution" in row:
        evaluate.check_measurement(row, run_id)
    else:
        require(not any(k in row for k in ("parents", "coverage", "tokens", "unfinished_calls",
                                           "service_calls", "token_status", *evaluate.USAGE_FIELDS)))
    refs, records, gaps = {}, [], []
    if diag is None:
        gaps.append("no_diagnosis")
    else:
        stats = experiment.measurement(row, diag["measurement"])
        require(evaluate.matches(stats, row, stats.keys()))
        require(("reasoning_tokens" in row) == ("reasoning_tokens" in stats))
        refs = detectors.signals(diag)
        records = diag["records"]
        if not row["coverage"]["tree_complete"]:
            gaps.append("incomplete_tree")
        if any(n is not None and not end for n, end in zip(records, diag["terminal"])):
            gaps.append("no_terminal")
        if row["unfinished_calls"]:
            gaps.append("unfinished_call")
        if row["execution"]["interruptions"]:
            gaps.append("interruption")
    result = outcome(row)
    if result == "unknown":
        gaps.append("unassessed")
    mismatches = []
    if result == "failed":
        expected = evaluate.CASES[row["scenario_id"]]["expected"]
        mismatches = sorted(k for k in expected if not evaluate.matches(expected, row["observed"], [k]))
    return dict(run_id=run_id, scenario_id=row["scenario_id"], status=row["status"], outcome=result,
                mismatches=mismatches, complete=not gaps, gaps=gaps, records=records,
                detectors=detectors.observations(row, refs, not gaps))


def ratio(n, d):
    return round(n / d, 6) if d else None


def summary(cards, name):
    eligible = [card for card in cards if name in card["detectors"]]
    hits = [card for card in eligible if card["detectors"][name]["verdict"] == "observed"]
    counts = Counter(card["outcome"] for card in hits)
    failures = sum(card["outcome"] == "failed" for card in eligible)
    unknown = sum(card["detectors"][name]["verdict"] == UNKNOWN for card in eligible)
    reviews = Counter(card["detectors"][name].get("review", {}).get("attribution") for card in hits)
    reviewed = reviews["supported"] + reviews["rejected"]
    return dict(eligible=len(eligible), observed=len(hits), insufficient_evidence=unknown,
                not_observed=len(eligible) - len(hits) - unknown,
                failed=counts["failed"], succeeded=counts["succeeded"], unknown=counts["unknown"],
                failed_scenarios=len({c["scenario_id"] for c in hits if c["outcome"] == "failed"}),
                failures=failures, coverage=ratio(counts["failed"], failures),
                failure_share=ratio(counts["failed"], counts["failed"] + counts["succeeded"]),
                reviewed=reviewed, supported=reviews["supported"],
                support_share=ratio(reviews["supported"], reviewed))


def report(path, signal_files=(), review_files=(), planned=None):
    rows = evaluate.load_runs(path)
    require(len({row["experiment_id"] for row in rows.values()}) == 1)
    if planned is not None:
        evaluate.check_trials(read(planned), rows.keys())
    signals = {}
    for diag in entries(signal_files):
        run_id = diag["measurement"]["run_id"]
        require(run_id not in signals)
        signals[run_id] = diag
    cards = {}
    skipped = 0
    for row in rows.values():
        if row["status"] == "skipped":
            require("execution" not in row and outcome(row) == "unknown")
            skipped += 1
            continue
        run_id = row["run_id"]
        cards[run_id] = attempt(row, signals.pop(run_id, None))
    require(not signals and cards)
    for record in entries(review_files):
        detectors.review(record, cards[record["run_id"]])
    # Group unresolved failure signatures for further investigation. A common
    # failed criterion is not a shared cause. Keep links to individual attempts.
    pending = defaultdict(list)
    owners = Counter()
    for card in cards.values():
        supported = [name for name, result in card["detectors"].items()
                     if result.get("review", {}).get("attribution") == "supported"]
        require(len(supported) <= 1)
        card["primary"] = supported[0] if supported else None
        if supported:
            owners[card["detectors"][card["primary"]]["review"]["owner"]] += 1
        elif card["outcome"] == "failed":
            pending[tuple(card["mismatches"])].append(card["run_id"])
    values = list(cards.values())
    counts = Counter(c["outcome"] for c in values)
    groups = [dict(fields=list(fields), run_ids=ids,
                   scenarios=len({cards[key]["scenario_id"] for key in ids}))
              for fields, ids in sorted(pending.items(), key=lambda p: (-len(p[1]), p[0]))]
    return dict(schema_version=1, profile_hash=next(iter(rows.values()))["profile_hash"],
                planned_trials=len(rows) if planned is not None else None,
                totals=dict(attempts=len(cards), skipped=skipped, succeeded=counts["succeeded"],
                            failed=counts["failed"], unknown=counts["unknown"],
                            unresolved=sum(map(len, pending.values()))),
                summary={name: summary(values, name) for name in CATALOG},
                catalog={k: dict(criterion=v[0], control=v[1]) for k, v in CATALOG.items()},
                owners=dict(owners.most_common()), pending=groups, cards=values)


def markdown(data):
    t = data["totals"]
    lines = ["# Разбор попыток", "",
             f"Профиль `{data['profile_hash'][:12]}`. Версия критериев {data['schema_version']}.",
             f"Начато {t['attempts']}, успешно {t['succeeded']}, неуспешно {t['failed']}, "
             f"без оценки {t['unknown']}, пропущено {t['skipped']}.",
             f"Провалов без подтверждённой причины — {t['unresolved']}."]
    if data["planned_trials"] is not None:
        lines.append(f"С планом сверено попыток с учётом пропусков — {data['planned_trials']}.")
    if data["owners"]:
        lines += ["", "## Где проверить исправление", ""]
        for owner, n in data["owners"].items():
            lines.append(f"- {detectors.OWNERS[owner].capitalize()} — {n} из {t['failed']} провалов по разметке.")
    lines += ["", "## Наблюдаемые признаки", "",
              "Одна попытка может попасть в несколько строк. Для каждого признака в столбце «Из провалов» "
              "указаны совпадения среди всех применимых провалов, включая случаи с неполными данными.", "",
              "| Признак | Совпадений | Из провалов | При успехе | Без оценки задачи | Недостаточно данных | Подтверждено из проверенных |",
              "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    ranked = sorted(data["summary"].items(), key=lambda item: (-item[1]["failed"], -item[1]["observed"], item[0]))
    for name, s in ranked:
        if s["observed"] + s["not_observed"]:
            failures = f"{s['failed']}/{s['failures']}" if s["failures"] else "—"
            support = f"{s['supported']}/{s['reviewed']}" if s["reviewed"] else "—"
            lines.append(f"| {CATALOG[name][0]} | {s['observed']} | {failures} | "
                         f"{s['succeeded']} | {s['unknown']} | {s['insufficient_evidence']} | "
                         f"{support} |")
    for group in data["pending"]:
        lines += ["", f"Требуют разбора — {', '.join(group['fields']) or 'общая оценка'}. "
                  f"Попыток {len(group['run_ids'])}, сценариев {group['scenarios']}."]
    for card in data["cards"]:
        label = {"failed": "провал", "succeeded": "успех", "unknown": "нет оценки"}[card["outcome"]]
        lines += ["", f"## {card['scenario_id']} · {label}", "", f"`{card['run_id']}`"]
        if not card["complete"]:
            lines.append("Ограничения вывода — " + ", ".join(GAPS[k] for k in card["gaps"]) + ".")
        if card["mismatches"]:
            lines.append(f"Расхождения — {', '.join(card['mismatches'])}.")
        if card["outcome"] == "failed" and not card["primary"]:
            lines.append("Причина остаётся открытой.")
        for name, result in card["detectors"].items():
            if result["verdict"] != "observed":
                continue
            review = result.get("review", {})
            refs = result.get("evidence", [])
            refs = refs + [ref for ref in review.get("evidence", []) if ref not in refs]
            sources = [f"участник {ref['participant']}, записи {', '.join(map(str, ref['events']))}" for ref in refs]
            sources.extend(result.get("fields", []))
            criterion = CATALOG[name][0]
            if card["primary"] == name:
                criterion = f"**Основная причина по разметке** — {criterion.lower()}"
            lines.append(f"- {criterion} ({' / '.join(sources)}). {CATALOG[name][1]}")
            if review:
                who = "человека" if review["source"] == "human" else "модели"
                if review["attribution"] == "supported":
                    message = f"область исправления — {detectors.OWNERS[review['owner']]}"
                else:
                    message = "гипотеза отклонена" if review["attribution"] == "rejected" else "вклад не установлен"
                lines.append(f"  По оценке {who} {message}.")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Сопоставить результаты серии с локальными признаками поведения")
    parser.add_argument("--runs", required=True, type=Path, help="Одна серия результатов finish в JSONL")
    parser.add_argument("--signals", action="append", default=[], type=Path, help="Результат diagnose или серия JSONL")
    parser.add_argument("--reviews", action="append", default=[], type=Path, help="Дополнительная разметка JSONL")
    parser.add_argument("--planned", type=Path, help="Проверить наличие всех запланированных попыток")
    parser.add_argument("--markdown", action="store_true")
    args = parser.parse_args()
    try:
        data = report(args.runs, args.signals, args.reviews, args.planned)
        print(markdown(data) if args.markdown else json.dumps(data, ensure_ascii=False, allow_nan=False))
    except (OSError, KeyError, TypeError, AttributeError, IndexError, ValueError, RecursionError, OverflowError):
        parser.error("Проверьте файлы серии, результаты оценки, измерения и номера событий")


if __name__ == "__main__":
    main()
