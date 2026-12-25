"""Contract checks without a dependency on a second project or a model."""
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
import evaluate
import experiment
import regression


class Attempt(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = Path(tmp.name) / "attempt"
        self.args = Namespace(root=ROOT, directory=self.directory, experiment="search", variant="base",
                              trial="1", client="codex", model="example", format="native",
                              limits='{"turns":1}', tool=["read"], case="code-index", profile=3,
                              index=None, delegation=None, duration=None, evidence=None, measurement=None, status="assessed")
        self.row = dict(run_id="a" * 32, client="codex", measurement_mode="passive", token_source="native")
        self.data = dict(schema_version=1, parents=[None], run_id=self.row["run_id"], format="native", client="codex",
                         measurement_mode="passive", service_calls=0, unfinished_calls=0,
                         coverage=dict(sessions=1, read_sessions=1, measured_sessions=1, tree_complete=True,
                                       known_tokens=100, main_tokens=100, child_tokens=0),
                         execution=dict.fromkeys(evaluate.EXECUTION_COUNTS, 0), total_tokens=100,
                         usage=dict(input_tokens=90, cached_input_tokens=60, cache_creation_tokens=0,
                                    output_tokens=10, reasoning_tokens=5, status="complete"))

    def test_usage_pricing_and_rejected_inputs(self):
        stats = experiment.measurement(self.row, self.data)
        self.assertNotIn("cost", stats)
        self.assertNotIn("repeats", stats)
        self.assertEqual(evaluate.reprice(stats, dict(input=2, cached_input=1, output=4)), .00016)
        for key, value in [("schema_version", True), ("client", "claude"), ("run_id", "b"*32),
                           ("format", "events"), ("measurement_mode", "active"), ("service_calls", 1),
                           ("outcome", "success"), ("coverage.main_tokens", 90), ("coverage.sessions", 2),
                           ("coverage.tree_complete", False), ("usage.cached_input_tokens", 95),
                           ("usage.cache_creation_tokens", 40), ("usage.output_tokens", 0),
                           ("usage.reasoning_tokens", 11), ("usage.status", "partial"),
                           ("usage.input_tokens", True), ("execution.turns", -1)]:
            data = copy.deepcopy(self.data)
            target = data
            if "." in key:
                parent, key = key.split(".")
                target = data[parent]
            target[key] = value
            with self.subTest(field=key), self.assertRaises(ValueError):
                experiment.measurement(self.row, data)

    def test_incomplete_measurement(self):
        self.data.update(parents=[None, 0], total_tokens=None, usage=dict(input_tokens=None, output_tokens=None,
                         cached_input_tokens=None, cache_creation_tokens=None, status="partial"))
        self.data["coverage"].update(sessions=2, child_tokens=None, tree_complete=False)
        stats = experiment.measurement(self.row, self.data)
        self.assertIsNone(stats["tokens"])
        self.assertEqual(stats["coverage"]["known_tokens"], 100)
        self.assertNotIn("delegations", stats)
        self.assertIsNone(evaluate.reprice(stats, {}))

    def test_automatic_grade_and_untrusted_inputs(self):
        row = experiment.prepare(self.args)
        self.assertTrue(evaluate.valid_run_id(row["run_id"]))
        answer = evaluate.CASES["code-index"]["expected"].copy()
        del answer["files_changed"]
        experiment.write_new(self.directory / "answer.json", answer)
        self.assertTrue(experiment.finish(self.args)["verification"]["passed"])
        self.args.evidence = self.directory / "evidence.json"
        experiment.write_new(self.args.evidence, {"files_changed": []})
        with self.assertRaises(ValueError):
            experiment.finish(self.args)
        self.args.evidence = None
        for change in (dict(tokens=5), dict(fixture_hash="0"*64), dict(profile_hash="0"*64),
                       dict(measurement_mode="active"), dict(schema_version=2)):
            (self.directory / "run.json").write_text(json.dumps(row | change))
            with self.assertRaises(ValueError):
                experiment.finish(self.args)

    def test_partial_grader_needs_independent_evidence(self):
        self.args.case = "research"
        experiment.prepare(self.args)
        with self.assertRaisesRegex(ValueError, "evidence"):
            experiment.finish(self.args)
        self.args.evidence = self.directory / "evidence.json"
        experiment.write_new(self.args.evidence, dict(explained=["strip", "upper"], value="AB"))
        self.assertTrue(experiment.finish(self.args)["verification"]["passed"])
        self.args.evidence, self.args.status = None, "interrupted"
        row = experiment.finish(self.args)
        self.assertNotIn("verification", row)
        self.assertNotIn("observed", row)
        self.assertNotIn("tokens", row)

    def test_schema_drift(self):
        enum = dict(enum=["example"])
        props = {"observed_skills": dict(items=enum),
                 "agent_reports": dict(items=dict(properties=dict(skill=enum))),
                 "history": dict(properties=dict(skills=dict(items=enum)))}
        with self.assertRaisesRegex(ValueError, "capture-lessons"):
            experiment.check_skills(dict(properties=props))
        props["observed_skills"] = dict(items=dict(enum=["other"]))
        with self.assertRaisesRegex(ValueError, "расходятся"):
            experiment.check_skills(dict(properties=props))

    def measured_pair(self):
        case = evaluate.CASES["research"]
        base = dict(self.row, **evaluate.hashes(case), schema_version=1, experiment_id="delegation",
                    trial="1", status="assessed", profile=evaluate.profiles(ROOT)[3].name,
                    profile_hash="d"*64, scenario_id="research", model="example", duration=10,
                    tools=["read"], limits={"turns": 1}, observed=case["expected"])
        shared = experiment.measurement(self.row, self.data)
        left = dict(base, **shared, delegation_policy="solo", variant="base")
        right = dict(base, **copy.deepcopy(shared), delegation_policy="allowed", variant="team")
        right.update(run_id="b"*32, parents=[None, 0, 1], delegations=2)
        right["coverage"].update(sessions=3, read_sessions=3, measured_sessions=3,
                                 main_tokens=70, child_tokens=30)
        right["execution"].update(tool_calls=2, delegations=2)
        return left, right

    def load(self, *rows):
        f = self.directory.parent / "runs.jsonl"
        f.write_text("".join(json.dumps(r) + "\n" for r in rows))
        return evaluate.load_runs(f)

    def test_saved_measurements_obey_the_passive_contract(self):
        a, _ = self.measured_pair()
        for change in (dict(token_status="reset"), dict(token_status="partial"), dict(service_calls=1),
                       dict(service_calls=False), dict(input_tokens=None), dict(cache_creation_tokens=35)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.load(a | change)
        for key in ("token_status", "cache_creation_tokens", "tokens"):
            with self.subTest(removed=key), self.assertRaises(ValueError):
                self.load({k: v for k, v in a.items() if k != key})
        partial = a | dict(token_status="partial", cached_input_tokens=None)
        self.assertIn(("research", "1"), self.load(partial))
        self.assertIsNone(evaluate.reprice(partial, {}))
        # Old passive rows did not require a participant tree or a breakdown.
        legacy = {k: v for k, v in a.items() if k not in (
            "delegation_policy", "token_status", "parents", "cache_creation_tokens")}
        self.assertIn(("research", "1"), self.load(legacy | dict(coverage=dict(tree_complete=True))))

    def test_unknown_totals_on_collection_and_reload(self):
        a, _ = self.measured_pair()
        self.data.update(total_tokens=None, usage=dict.fromkeys(evaluate.USAGE_FIELDS))
        self.data["coverage"].update(measured_sessions=0, known_tokens=0, main_tokens=None, child_tokens=None)
        a.pop("reasoning_tokens")
        for status in ("reset", "missing"):
            self.data["usage"]["status"] = status
            saved = a | experiment.measurement(self.row, self.data)
            self.assertIn(("research", "1"), self.load(saved))
        self.data["usage"]["status"] = "partial"
        with self.assertRaises(ValueError):
            experiment.measurement(self.row, self.data)
        with self.assertRaises(ValueError):
            self.load(saved | dict(token_status="partial"))
        with self.assertRaises(ValueError):
            self.load(saved | dict(input_tokens=0))

    def test_unfinished_calls_leave_growth_unknown(self):
        a, b = self.measured_pair()
        def report(before, after):
            return evaluate.compare(self.load(before), self.load(after), factor="delegation",
                                    planned={"research": ["1"]})

        for before, after in ((a, b | dict(unfinished_calls=1)), (a | dict(unfinished_calls=1), b)):
            result = report(before, after)
            self.assertEqual(regression.check(result)["status"], "passed")
            gate = regression.check(result, 0)
            self.assertEqual(gate["status"], "inconclusive")
            self.assertIn("unfinished_calls", gate["missing"])
        high = b | dict(unfinished_calls=1, duration=100)
        self.assertEqual(regression.check(report(a, high), 0)["status"], "inconclusive")
        bad = high | dict(observed=b["observed"] | {"value": "wrong"})
        self.assertIn("pass", regression.check(report(a, bad), 0)["failures"])

        # Failures do not enter paired medians but are part of the spent budget.
        extra = dict(trial="2", status="failed")
        left = self.load(a, a | extra | dict(run_id="c"*32, unfinished_calls=1))
        right = self.load(b, b | extra | dict(run_id="d"*32))
        result = evaluate.compare(left, right, factor="delegation", planned={"research": ["1", "2"]})
        self.assertEqual(result["execution"]["metrics"]["unfinished_calls"]["medians"], [0, 0])
        self.assertIn("unfinished_calls", regression.check(result, 0)["missing"])

    def test_isolate_delegation_and_validate_participants(self):
        a, b = self.measured_pair()
        def compare(before, after, **args):
            return evaluate.compare(self.load(before), self.load(after), **args)

        options = dict(factor="delegation", planned={"research": ["1"]})
        report = compare(a, b, **options)
        self.assertEqual(report["delegation"][1], dict(policy="allowed", attempts=1, complete_trees=1,
                         observed_calls=2, with_children=1, max_depth=2, child_tokens=30))
        self.assertEqual(report["delegation"][0]["max_depth"], 0)
        self.assertEqual(regression.check(report, 0)["status"], "passed")
        with self.assertRaises(ValueError):
            compare(a, b)
        with self.assertRaises(ValueError):
            compare(a, b, tool="read", **options)
        for changes in (dict(delegation_policy="solo"), dict(model="other"), dict(tools=[]),
                        dict(delegation_policy=None), dict(profile_hash="e"*64), dict(limits={"turns": 2}),
                        dict(parents=[None, 0, 2]), dict(coverage=b["coverage"] | {"child_tokens": 0})):
            with self.subTest(changed=changes), self.assertRaises(ValueError):
                compare(a, b | changes, **options)
        with self.assertRaises(ValueError):
            compare(a, b | dict(tools=["read", "new"]), factor="tools", tool="new")
        with self.assertRaises(ValueError):
            evaluate.compare(self.load(a, a | dict(trial="2", run_id="c"*32, delegation_policy="allowed")),
                             self.load(b, b | dict(trial="2", run_id="d"*32)), factor="delegation")

    def test_policy_does_not_imply_actual_delegation(self):
        a, b = self.measured_pair()
        def check(before, after):
            return regression.check(evaluate.compare(self.load(before), self.load(after),
                                    factor="delegation", planned={"research": ["1"]}))

        allowed = a | dict(run_id=b["run_id"], delegation_policy="allowed")
        self.assertEqual(check(a, allowed)["status"], "inconclusive")
        self.assertIn("no_observed_children", check(a, allowed)["missing"])
        violation = b | dict(run_id="c"*32, delegation_policy="solo")
        self.assertIn("solo_delegations", check(violation, b)["failures"])
        incomplete = copy.deepcopy(b)
        incomplete["coverage"].update(tree_complete=False, child_tokens=None)
        incomplete.pop("delegations")
        incomplete.update(token_status="partial", tokens=None, reasoning_tokens=None,
                          **dict.fromkeys(evaluate.USAGE_FIELDS))
        self.assertIn("incomplete_trees", check(a, incomplete)["missing"])

    def test_quality_failures_and_unknown_budget(self):
        a, b = self.measured_pair()
        def report(after):
            return evaluate.compare(self.load(a), self.load(after), factor="delegation",
                                    planned={"research": ["1"]})

        wrong = b | dict(observed=b["observed"] | {"value": "wrong"})
        self.assertIn("pass", regression.check(report(wrong))["failures"])
        stopped = b | dict(status="interrupted")
        self.assertIn("completion", regression.check(report(stopped))["failures"])
        self.assertEqual(regression.check(report(b | dict(duration=None)), 0)["status"], "inconclusive")
        self.assertEqual(regression.check(report(b | dict(duration=11)), 10)["status"], "passed")
        self.assertIn("duration_per_success", regression.check(report(b | dict(duration=11.1)), 10)["failures"])
        for n in (float("inf"), float("nan"), -1):
            with self.assertRaises(ValueError):
                regression.check(report(b), n)

    def test_actual_delegation_is_unknown_without_measurement(self):
        a, b = self.measured_pair()
        for key in ("execution", "unfinished_calls", "parents", "coverage", "delegations", "tokens",
                    *evaluate.TOKEN_FIELDS, "token_status", "reasoning_tokens", "cache_creation_tokens"):
            b.pop(key)
        report = evaluate.compare(self.load(a), self.load(b), factor="delegation", planned={"research": ["1"]})
        self.assertIsNone(report["delegation"][1]["max_depth"])
        self.assertIsNone(report["delegation"][1]["child_tokens"])
        self.assertIsNone(report["recorded"][1]["tokens_per_success"])
        gate = regression.check(report, 10)
        self.assertEqual(gate["status"], "inconclusive")
        self.assertIn("tokens_per_success", gate["missing"])
        with self.assertRaises(ValueError):
            self.load(b | dict(delegations=0))

    def test_gate_compares_prices_and_preserves_attempt_gaps(self):
        a, b = self.measured_pair()
        b["cached_input_tokens"] = 0
        priced = dict(input=2, cached_input=1, output=4)
        report = evaluate.compare(self.load(a), self.load(b), prices=priced, factor="delegation",
                                  planned={"research": ["1"]})
        self.assertEqual(regression.check(report, 0)["failures"], ["cost_per_success"])
        skipped = {k: a[k] for k in (*evaluate.CONTROLS, "profile", "profile_hash", "scenario_id")}
        skipped.update(status="skipped", trial="2")
        report = evaluate.compare(self.load(a, skipped | dict(delegation_policy="solo")),
                                  self.load(b, skipped | dict(delegation_policy="allowed")),
                                  factor="delegation", planned={"research": ["1", "2"]})
        self.assertEqual(regression.check(report)["status"], "inconclusive")
        self.assertEqual(report["recorded"][0]["planned_success_rate"], 0.5)
        self.assertEqual(report["recorded"][0]["attempts"], 1)

    def test_cli_fails_closed_with_machine_readable_reasons(self):
        a, b = self.measured_pair()
        base = self.directory.parent
        for name, row in (("before", a), ("after", b | dict(duration=20)), ("plan", {"research": ["1"]})):
            (base / name).write_text(json.dumps(row))
        cli = [sys.executable, "-B", evaluate.__file__, "compare", "--before", base / "before",
               "--after", base / "after", "--factor", "delegation"]
        for opts in (["--max-growth-percent", "5"], ["--check-regressions"]):
            self.assertNotEqual(subprocess.run(cli + opts, capture_output=True).returncode, 0)
        run = subprocess.run(cli + ["--planned", base / "plan", "--check-regressions",
                                    "--max-growth-percent", "5"], capture_output=True)
        self.assertEqual(run.returncode, 1, run.stderr)
        verdict = json.loads(run.stdout)["regression_check"]
        self.assertEqual(verdict["status"], "failed")
        self.assertIn("duration_per_success", verdict["failures"])
