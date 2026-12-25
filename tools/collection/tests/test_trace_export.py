"""Use only synthetic trials, with no dependency on a client or judge."""
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from test_diagnosis import ROOT, run_row, sample
import diagnosis
import evaluate
import trace_export
from strict_json import read


class ExportTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.runs = self.folder / "runs.jsonl"
        self.traces = self.folder / "traces.jsonl"
        self.row = run_row(sample()) | dict(model="private-model", variant="private-variant")
        self.trace = dict(run_id=self.row["run_id"], steps=[dict(source="agent", message="Чтение"),
                                                          dict(source="tool", message="Вывод")])
        self.write(self.runs, [self.row])
        self.write(self.traces, [self.trace])

    @staticmethod
    def write(path, rows):
        path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")

    def test_selected_trials_keep_order_and_exclude_metadata(self):
        second = run_row(sample(2), wrong=False) | dict(model="private-model", variant="private-variant")
        self.write(self.runs, [second, self.row])
        other = self.trace | dict(run_id=second["run_id"])
        self.write(self.traces, [other, self.trace])
        rows = trace_export.rows(self.runs, self.traces)
        self.assertEqual([(r["run_idx"], r["is_correct"]) for r in rows], [(1, True), (0, False)])
        self.assertEqual(set(rows[0]), {"model_id", "benchmark", "problem_id", "run_idx",
                                       "is_correct", "prompt_text", "response_text"})
        self.assertEqual(json.loads(rows[0]["response_text"]), {"steps": other["steps"]})
        for marker in ("private-", second["run_id"], self.row["run_id"], "verification", "observed"):
            self.assertNotIn(marker, json.dumps(rows))
        self.write(self.traces, [other])
        self.assertEqual(trace_export.rows(self.runs, self.traces), rows[:1])

    def test_plan_and_public_prompts_across_all_lab_cases(self):
        plan = ROOT / "stores/evals/diagnosis.json"
        series, traces = [], []
        for name, trials in read(plan).items():
            self.assertIn(name, evaluate.PREPARABLE)
            self.assertEqual(trials, [str(i) for i in range(1, 11)])
            for trial in trials:
                row = run_row(sample(len(series) + 1), name=name, wrong=int(trial) % 2 == 0)
                series.append(row | dict(trial=trial))
                traces.append(self.trace | dict(run_id=row["run_id"]))
        self.write(self.runs, series)
        self.write(self.traces, traces)
        report = diagnosis.report(self.runs, planned=plan)
        self.assertEqual(report["planned_trials"], 100)
        self.assertEqual(report["totals"]["succeeded"], 50)
        self.assertEqual(report["totals"]["failed"], 50)
        rows = trace_export.rows(self.runs, self.traces)
        self.assertEqual(len({(r["problem_id"], r["run_idx"]) for r in rows}), 100)
        for i, row in enumerate(rows):
            self.assertEqual((row["run_idx"], row["is_correct"]), (i % 10, i % 2 == 0))
            self.assertIn(evaluate.CASES[row["problem_id"]]["prompt"], row["prompt_text"])
        self.write(self.runs, series[:-1])
        with self.assertRaises(ValueError):
            diagnosis.report(self.runs, planned=plan)

    def test_reject_ambiguous_malformed_or_unassessed_rows(self):
        for bad in ([], [self.trace, self.trace], [self.trace | dict(run_id="a"*32)],
                    [self.trace | dict(label=True)], [self.trace | dict(steps=[])],
                    [self.trace | dict(steps=[dict(source="judge", message="label")])],
                    [self.trace | dict(steps=[dict(source="tool", message=" ")])]):
            self.write(self.traces, bad)
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                trace_export.rows(self.runs, self.traces)
        self.write(self.traces, [self.trace])
        for rows in ([run_row(sample(), status="blocked")], [self.row | dict(verification={"passed": True})],
                     [self.row, run_row(sample(2)) | dict(variant="private-variant")]):
            self.write(self.runs, rows)
            with self.assertRaises(ValueError):
                trace_export.rows(self.runs, self.traces)

    def test_no_overwrite_or_partial_preview_on_invalid_input(self):
        for target in (ROOT / "blocked.parquet", self.folder / "cache_autofa.parquet", self.traces):
            with self.assertRaises(ValueError):
                trace_export.write_parquet([], target)
        self.write(self.traces, [self.trace, self.trace | dict(run_id="private-id")])
        result = subprocess.run([sys.executable, "-B", trace_export.__file__, "--runs", self.runs,
                                 "--traces", self.traces], capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertNotIn("private-id", result.stderr)

    @unittest.skipUnless(importlib.util.find_spec("pyarrow"), "Для чтения Parquet нужен PyArrow")
    def test_parquet_round_trip(self):
        import pyarrow.parquet as parquet
        rows = trace_export.rows(self.runs, self.traces)
        path = self.folder / "pilot.parquet"
        trace_export.write_parquet(rows, path)
        with self.assertRaises(FileExistsError):
            trace_export.write_parquet(rows, path)
        self.assertEqual(parquet.read_table(path).to_pylist(), rows)
