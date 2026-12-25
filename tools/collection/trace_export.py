"""Prepare explicitly selected, sanitized trajectories for offline failure discovery."""
import argparse
from collections import Counter
import json
from pathlib import Path

import diagnosis
import evaluate
from detectors import require
from paths import ROOT


def rows(runs, traces):
    # No automatic access to original logs. Keep the evaluator label outside the
    # trajectory, and omit run IDs, model names, extra metadata and private paths.
    attempts = evaluate.load_runs(runs)
    require(len({(r["experiment_id"], r["client"], r["model"]) for r in attempts.values()}) == 1)
    series = {row["run_id"]: row for row in attempts.values() if row["status"] != "skipped"}
    repeats = Counter()
    indices = {}
    for key in sorted(attempts, key=lambda k: (k[0], len(k[1]), k[1])):
        row = attempts[key]
        if row["status"] != "skipped":
            indices[row["run_id"]] = repeats[key[0]]
            repeats[key[0]] += 1
    prepared = []
    for trace in diagnosis.entries([traces]):
        require(isinstance(trace, dict) and trace.keys() == {"run_id", "steps"})
        require(trace["run_id"] in series)
        row = series.pop(trace["run_id"])
        card = diagnosis.attempt(row, None)
        require(card["outcome"] != "unknown")
        steps = trace["steps"]
        require(isinstance(steps, list) and steps)
        for step in steps:
            require(isinstance(step, dict) and step.keys() == {"source", "message"}
                    and step["source"] in ("agent", "tool", "user")
                    and isinstance(step["message"], str) and step["message"].strip())
        name = row["scenario_id"]
        case = evaluate.CASES[name]
        if name == "code-index":
            prompt = evaluate.code_index.inputs(case)[0]["TASK.md"]
        elif name in evaluate.TARIFFS:
            prompt = evaluate.tariff.public_files(case)["TASK.md"]
        elif name in evaluate.REVIEWS:
            prompt = evaluate.review_cases.inputs(case)[0]["TASK.md"]
        else:
            prompt = evaluate.reading_files(case)["TASK.md"]
        prepared.append(dict(model_id="local", benchmark="pilot", problem_id=name,
                             run_idx=indices[trace["run_id"]], is_correct=card["outcome"] == "succeeded",
                             prompt_text=prompt, response_text=json.dumps({"steps": steps}, ensure_ascii=False)))
    require(prepared)
    return prepared


def write_parquet(data, target):
    require(target.suffix == ".parquet" and not target.name.endswith("_autofa.parquet")
            and not target.resolve().is_relative_to(ROOT))
    try:
        import pyarrow
        import pyarrow.parquet as parquet
    except ImportError:
        raise ValueError("Для Parquet нужен PyArrow. Без --parquet доступен просмотр строк.") from None
    table = pyarrow.Table.from_pylist(data)
    with target.open("xb") as file:
        parquet.write_table(table, file)


def main():
    parser = argparse.ArgumentParser(description="Подготовить строки только из проверенной обезличенной выборки")
    parser.add_argument("--runs", required=True, type=Path)
    parser.add_argument("--traces", required=True, type=Path)
    parser.add_argument("--parquet", type=Path, help="Новый локальный файл вне коллекции. По умолчанию просмотр JSONL")
    args = parser.parse_args()
    try:
        data = rows(args.runs, args.traces)
        if args.parquet:
            write_parquet(data, args.parquet)
        else:
            for record in data:
                print(json.dumps(record, ensure_ascii=False))
    except (OSError, KeyError, TypeError, AttributeError, IndexError, ValueError, RecursionError, OverflowError):
        parser.error("Проверьте выбранные трассы, оценки и выходной файл. Для Parquet требуется PyArrow.")


if __name__ == "__main__":
    main()
