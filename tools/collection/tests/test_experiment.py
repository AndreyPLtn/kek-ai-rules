"""Contract checks without a dependency on a second project or a model."""
import copy
import json
import sys
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/collection"))
import evaluate
import experiment


class Attempt(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = Path(tmp.name) / "attempt"
        self.args = Namespace(root=ROOT, directory=self.directory, experiment="search", variant="base",
                              trial="1", client="codex", model="example", format="native",
                              limits='{"turns":1}', tool=["read"], case="code-index", profile=3,
                              index=None, duration=None, evidence=None, measurement=None, status="assessed")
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
