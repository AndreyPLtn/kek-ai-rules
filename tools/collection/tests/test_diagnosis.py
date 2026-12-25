"""Offline tests of the join, observation and attribution boundaries."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/collection"))
import detectors
import diagnosis
import evaluate
import experiment


def sample(n=1):
    # A complete trace can lack token accounting.
    counts = dict.fromkeys(evaluate.EXECUTION_COUNTS, 0)
    counts.update(turns=1, tool_calls=2, observed_failures=2, repeated_inputs=1)
    data = dict(schema_version=1, run_id=f"{n:032x}", parents=[None], client="codex", format="native",
                measurement_mode="passive", service_calls=0, unfinished_calls=0, execution=counts,
                total_tokens=None, usage=dict(status="missing", **dict.fromkeys(evaluate.USAGE_FIELDS)),
                coverage=dict(sessions=1, read_sessions=1, measured_sessions=0, tree_complete=True,
                              known_tokens=0, main_tokens=None, child_tokens=None))
    signal = dict(detector="retry_failed", participant=0, events=[3, 4, 5, 6])
    return dict(schema_version=1, measurement=data, records=[8], terminal=[True], signals=[signal])


def run_row(diag, *, wrong=True, status="assessed", name="research"):
    case = evaluate.CASES[name]
    key = diag["measurement"]["run_id"]
    row = dict(schema_version=1, experiment_id="study", variant="base", trial=str(int(key, 16)),
               profile=evaluate.profiles(ROOT)[3].name, profile_hash="d"*64, scenario_id=name,
               client="codex", model="example", tools=["read"], limits={"turns": 1},
               token_source="native", measurement_mode="passive", status=status, **evaluate.hashes(case))
    if status != "skipped":
        row["run_id"] = key
        row.update(experiment.measurement(row, copy.deepcopy(diag["measurement"])))
    if status == "assessed":
        row["observed"] = evaluate.control(name, case["fixture"])
        if wrong:
            row["observed"].update(case["negative"])
        row["verification"] = dict(evaluate.verdict(row), passed=evaluate.passed(row))
    return row


def review(diag, **changes):
    return dict(schema_version=1, run_id=diag["measurement"]["run_id"], detector="missing_check",
                source="human", owner="workflow", attribution="supported", verdict="observed",
                evidence=[dict(participant=0, events=[1, 8])]) | changes


class DiagnosisTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.diag = sample()
        self.row = run_row(self.diag)

    def write(self, name, rows):
        path = self.base / name
        path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
        return path

    def report(self, rows, signals=(), reviews=()):
        return diagnosis.report(self.write("runs", rows), [self.write("signals", signals)] if signals else [],
                                [self.write("reviews", reviews)] if reviews else [])

    def test_finish_uses_only_validated_measurement(self):
        folder = self.base / "attempt"
        args = Namespace(root=ROOT, directory=folder, experiment="study", variant="base", trial="1",
                         client="codex", model="example", format="native", limits='{"turns":1}',
                         tool=["read"], case="research", profile=3, index=None, duration=None,
                         evidence=None, measurement=None, status="assessed", diagnosis=self.base / "signal")
        manifest = experiment.prepare(args)
        data = self.diag["measurement"]
        data["run_id"] = manifest["run_id"]
        experiment.write_new(args.diagnosis, self.diag)
        with self.assertRaisesRegex(ValueError, "evidence"):
            experiment.finish(args)
        args.evidence = self.write("answer", [dict(value="AB", explained=["strip", "upper"])])
        result = experiment.finish(args)
        self.assertTrue(result["verification"]["passed"])
        self.assertEqual(result.keys() & self.diag.keys(), {"schema_version"})
        command = [sys.executable, "-B", experiment.__file__, "finish", "--directory", folder,
                   "--diagnosis", args.diagnosis, "--evidence", args.evidence]
        self.assertEqual(json.loads(subprocess.check_output(command)), result)
        self.assertNotEqual(subprocess.run(command + ["--unmeasured"], capture_output=True).returncode, 0)
        args.diagnosis = None
        args.measurement = self.write("measure", [data])
        self.assertEqual(experiment.finish(args), result)
        args.measurement = None
        for change in (dict(measurement=data | dict(run_id="e"*32)), dict(terminal=[1]),
                       dict(schema_version=True), dict(verification=True), dict(records=[4])):
            args.diagnosis = self.write("signal", [self.diag | change])
            with self.subTest(change=change), self.assertRaises(ValueError):
                experiment.finish(args)

    def test_only_matching_attempts_and_measurements_can_join(self):
        other = run_row(sample(2))
        for rows, signals in (([self.row], [sample(2)]), ([self.row], [self.diag, self.diag]),
                              ([self.row, other | dict(run_id=self.row["run_id"])], []),
                              ([self.row, other | dict(experiment_id="other")], []),
                              ([self.row | dict(run_id="bad")], [])):
            with self.subTest(rows=len(rows), signals=len(signals)), self.assertRaises(ValueError):
                self.report(rows, signals)
        data = self.diag["measurement"]
        for change in (dict(client="claude"), dict(service_calls=1), dict(format="events"),
                       dict(usage=data["usage"] | dict(reasoning_tokens=None)),
                       dict(execution=data["execution"] | dict(turns=2))):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.report([self.row], [self.diag | dict(measurement=data | change)])

    def test_verdict_is_recomputed_and_unassessed_results_stay_unknown(self):
        for change in (dict(verification=self.row["verification"] | dict(passed=0)),
                       dict(observed=evaluate.CASES["research"]["expected"]),
                       dict(observed={"value": "wrong"}), dict(status="blocked")):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.report([self.row | change])
        rows = [run_row(sample(i), status=s) for i, s in enumerate(("blocked", "failed", "interrupted", "skipped"))]
        result = self.report(rows)
        self.assertEqual(result["totals"], dict(attempts=3, skipped=1, succeeded=0, failed=0, unknown=3, unresolved=0))
        self.assertEqual(result["pending"], [])
        self.assertIsNone(result["summary"]["retry_failed"]["coverage"])
        with self.assertRaises(ValueError):
            self.report(rows, [sample(3)])

    def test_only_complete_attempts_establish_absence(self):
        card = diagnosis.attempt(self.row, self.diag)
        self.assertTrue(card["complete"])
        self.assertEqual(card["detectors"]["retry_cleared"]["verdict"], "not_observed")
        self.assertEqual(card["detectors"]["missing_check"]["verdict"], detectors.UNKNOWN)
        no_trace = diagnosis.attempt(self.row, None)
        self.assertEqual(no_trace["gaps"], ["no_diagnosis"])
        self.assertEqual(no_trace["detectors"]["retry_failed"]["verdict"], detectors.UNKNOWN)
        partial = sample()
        partial.update(records=[8, None], terminal=[True, False])
        partial["measurement"]["parents"].append(0)
        partial["measurement"]["coverage"].update(sessions=2, tree_complete=False)
        interrupted = sample()
        interrupted["measurement"]["execution"]["interruptions"] = 1
        unfinished = sample()
        unfinished["measurement"].update(unfinished_calls=1)
        unfinished["measurement"]["execution"]["tool_calls"] = 3
        unfinished["signals"].append(dict(detector="unfinished_call", participant=0, events=[7]))
        for diag, gap in ((partial, "incomplete_tree"), (interrupted, "interruption"),
                          (unfinished, "unfinished_call"), (sample() | dict(terminal=[False]), "no_terminal")):
            card = diagnosis.attempt(run_row(diag), diag)
            self.assertFalse(card["complete"])
            self.assertEqual(card["gaps"], [gap])
            self.assertEqual(card["detectors"]["retry_failed"]["verdict"], "observed")
            self.assertEqual(card["detectors"]["retry_cleared"]["verdict"], detectors.UNKNOWN)
            for record in (review(diag), review(diag, verdict="not_observed", attribution="unresolved", owner="unknown")):
                with self.assertRaises(ValueError):
                    detectors.review(record, card)
            for name in ("missing_check", "lost_finding"):
                with self.assertRaises(ValueError):
                    detectors.review(review(diag, detector=name, attribution="unresolved", owner="unknown"), card)
        with self.assertRaises(ValueError):
            detectors.signals(partial | dict(terminal=[True, True]))

    def test_diagnostic_envelope_and_reference_bounds(self):
        for change in (dict(schema_version=True), dict(raw="marker"), dict(records=[None]),
                       dict(records=[0]), dict(records=[8, 8]), dict(records=[True]),
                       dict(terminal=[1]), dict(terminal=[]), dict(terminal=True), dict(signals={}),
                       dict(signals=self.diag["signals"] * 2)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                detectors.signals(self.diag | change)
        signal = self.diag["signals"][0]
        for change in (dict(detector="missing_check"), dict(participant=-1), dict(participant=1),
                       dict(participant=False), dict(message="marker"), dict(events=[]),
                       dict(events=[3]), dict(events=[0, 1]), dict(events=[1, 9]),
                       dict(events=[True, 4]), dict(events=[4, 3]), dict(events=[3, 3]),
                       dict(events=[1, 2, 3, 4, 5])):
            with self.subTest(change=change), self.assertRaises(ValueError):
                detectors.signals(self.diag | dict(signals=[signal | change]))
        ref = dict(participant=0, events=list(range(1, 65)))
        detectors.check_references([ref], [64])
        for refs, lengths in (([ref], [None]), ([ref, ref], [64]), ([ref | dict(events=list(range(1, 66)))], [65])):
            with self.assertRaises(ValueError):
                detectors.check_references(refs, lengths)

    def test_count_constraints_and_overlapping_detections(self):
        failed = self.diag["signals"][0]
        cleared = dict(detector="retry_cleared", participant=0, events=[5, 6, 7, 8])
        triple = dict(detector="repeated_triplet", participant=0, events=[3, 5, 7])
        unfinished = dict(detector="unfinished_call", participant=0, events=[7])
        for signals, calls, failures, open_count in (([failed], 2, 1, 0), ([cleared], 2, 0, 0),
                                                     ([triple], 2, 0, 0), ([unfinished], 1, 0, 0),
                                                     ([], 1, 0, 1), ([failed], 1, 2, 0)):
            data = sample()
            data["measurement"]["execution"].update(tool_calls=calls, observed_failures=failures)
            data["measurement"]["unfinished_calls"] = open_count
            with self.subTest(signals=signals), self.assertRaises(ValueError):
                detectors.signals(data | dict(signals=signals))
        self.diag["measurement"]["execution"].update(tool_calls=3, repeated_inputs=2)
        refs = detectors.signals(self.diag | dict(signals=[failed, cleared, triple]))
        self.assertEqual({k for k, v in refs.items() if v}, {"retry_failed", "retry_cleared", "repeated_triplet"})
        for events, starts, repeats, failures in (([failed, cleared], 2, 2, 2), ([failed, cleared], 3, 1, 2),
                                                 ([failed, cleared], 3, 2, 3), ([triple], 3, 1, 0)):
            self.diag["measurement"]["execution"].update(tool_calls=starts, repeated_inputs=repeats,
                                                        observed_failures=failures)
            with self.subTest(events=events, starts=starts, repeats=repeats), self.assertRaises(ValueError):
                detectors.signals(self.diag | dict(signals=events))

    def test_streamed_counts_only_include_completions(self):
        diag = sample()
        data = diag["measurement"]
        data["execution"]["repeated_inputs"] = 0
        with self.assertRaises(ValueError):
            detectors.signals(diag)
        # A completion can omit the command already present in an earlier start.
        data["format"] = "events"
        data["unfinished_calls"] = 1
        diag["signals"].extend([dict(detector="unfinished_call", participant=0, events=[7]),
                                dict(detector="repeated_triplet", participant=0, events=[3, 5, 7])])
        self.assertEqual(len(detectors.signals(diag)["repeated_triplet"]), 1)
        data["format"] = "native"
        data["execution"]["repeated_inputs"] = 2
        with self.assertRaises(ValueError):
            detectors.signals(diag)

    def test_review_requires_evidence_and_cannot_relabel_a_signal(self):
        record = review(self.diag)
        for change in (dict(source="model"), dict(owner="unknown"), dict(attribution="unresolved"),
                       dict(verdict="not_observed"), dict(evidence=[]), dict(reason="marker"),
                       dict(detector="retry_cleared"), dict(detector="example_override"),
                       dict(detector="retry_failed", verdict="not_observed", attribution="unresolved", owner="unknown")):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.report([self.row], [self.diag], [record | change])
        for extra in (record, record | dict(detector="ignored_evidence")):
            with self.assertRaises(ValueError):
                self.report([self.row], [self.diag], [record, extra])
        with self.assertRaises(ValueError):
            self.report([run_row(self.diag, wrong=False)], [self.diag], [record])
        model = record | dict(source="model", attribution="unresolved", owner="unknown")
        result = self.report([self.row], [self.diag], [model])
        self.assertIsNone(result["cards"][0]["primary"])
        self.assertEqual(result["summary"]["missing_check"]["observed"], 1)
        self.assertIsNone(result["summary"]["missing_check"]["support_share"])

    def test_shares_distinguish_attempts_scenarios_and_judgments(self):
        a, b, c, d, e, f, g = map(sample, range(1, 8))
        rows = [run_row(a), run_row(b), run_row(c, wrong=False), run_row(d, status="interrupted"), run_row(e),
                run_row(f, wrong=False), run_row(g, wrong=False)]
        reviews = [review(a, detector="retry_failed"),
                   review(b, detector="retry_failed", owner="unknown", attribution="rejected")]
        data = self.report(rows, [g, f, d, c, b, a], reviews)
        summary = data["summary"]["retry_failed"]
        self.assertEqual(summary, dict(eligible=7, observed=6, insufficient_evidence=1, not_observed=0,
                         failed=2, succeeded=3, unknown=1, failed_scenarios=1, failures=3, coverage=0.666667,
                         failure_share=0.4, reviewed=2, supported=1, support_share=0.5))
        self.assertEqual(data["cards"][0]["primary"], "retry_failed")
        self.assertEqual(data["owners"], {"workflow": 1})
        self.assertEqual(data["pending"], [dict(fields=["explained", "files_changed"],
                         run_ids=[rows[1]["run_id"], rows[4]["run_id"]], scenarios=1)])
        self.assertIsNone(data["summary"]["retry_cleared"]["failure_share"])

    def test_artifacts_independent_of_trace_and_unrelated_attempts(self):
        rows = [self.row, run_row(sample(2), name="test-conflict", wrong=False),
                run_row(sample(3), name="test-conflict"), run_row(sample(4), name="test-conflict", status="failed")]
        data = self.report(rows)
        self.assertNotIn("example_override", data["cards"][0]["detectors"])
        for name, key in (("example_conflict", "succeeded"), ("example_override", "failed")):
            s = data["summary"][name]
            self.assertEqual((s["eligible"], s["insufficient_evidence"], s[key], s["failures"]), (3, 1, 1, 1))

    def test_report_and_errors_exclude_raw_values(self):
        marker = "synthetic-marker"
        self.row["observed"]["files_changed"] = [marker]
        result = self.report([self.row | dict(model=marker)], [self.diag])
        self.assertNotIn(marker, json.dumps(result))
        self.assertNotIn(marker, diagnosis.markdown(result))
        path = self.base / "input"
        cmd = [sys.executable, "-B", diagnosis.__file__, "--runs", self.base / "runs", "--reviews", path]
        for raw in ('{"key":1,"key":"synthetic-marker"}', json.dumps(review(sample(2))),
                    json.dumps(review(self.diag, owner=marker))):
            path.write_text(raw, encoding="utf-8")
            process = subprocess.run(cmd, text=True, capture_output=True)
            self.assertEqual(process.returncode, 2)
            self.assertEqual(process.stdout, "")
            self.assertNotIn(marker, process.stderr)
