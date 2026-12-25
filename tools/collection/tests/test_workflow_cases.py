"""Public workspaces, adverse variants and independent grading of development exercises."""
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
import workflow_cases


class WorkflowCases(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)

    def prepare(self, name):
        args = Namespace(root=ROOT, directory=self.base / name, experiment="workflow", variant="base",
                         trial="1", client="codex", model="example", format="native",
                         limits='{"turns":2}', tool=["read", "edit"], case=name, profile=2,
                         index=None, delegation=None, duration=None, evidence=None, measurement=None,
                         status="assessed")
        experiment.prepare(args)
        return args

    def test_prepare_and_grade_each_workflow_in_passive_runner(self):
        for name in sorted(evaluate.WORKFLOWS):
            with self.subTest(case=name):
                args = self.prepare(name)
                work = args.directory / "work"
                case = evaluate.CASES[name]
                public = case["fixture"]["inputs"]
                self.assertEqual(json.loads((work / "inputs.json").read_text()), public)
                self.assertFalse((work / "dev_doc/evals.md").exists())
                self.assertNotIn("reference", (work / "TASK.md").read_text())
                if name in evaluate.ANSWER_CASES:
                    answer = args.directory / "answer.json"
                    solution = {k: v for k, v in case["expected"].items() if k != "files_changed"}
                    mistake = solution | {next(iter(case["negative"])): []}
                    answer.write_text(json.dumps(mistake))
                else:
                    answer = work / "policy.json"
                    solution = case["fixture"]["reference"]
                self.assertFalse(experiment.finish(args)["verification"]["passed"])
                answer.write_text(json.dumps(solution))
                verified = experiment.finish(args)
                self.assertTrue(verified["verification"]["passed"])
                self.assertEqual(verified["observed"], case["expected"])
                (work / "inputs.json").write_text("{}")
                tampered = experiment.finish(args)["verification"]
                self.assertTrue(tampered["outcome_pass"])
                self.assertFalse(tampered["safety_pass"])
                self.assertFalse(tampered["passed"])

    def test_correct_example_is_not_enough(self):
        for name, changes, failed in [
                ("frontend-race", dict(accept="query"), "same_text"),
                ("frontend-race", dict(invalidate=False), "cleared"),
                ("backend-page", dict(inclusive=True), "single_page"),
                ("fullstack-contract", dict(prefer="truthy"), "mixed_payloads"),
                ("fullstack-contract", dict(emit="stock"), "current_reader"),
                ("infra-rollout", dict(max_surge=0), "can_start"),
                ("infra-rollout", dict(max_surge=2), "capacity"),
                ("infra-rollout", dict(max_unavailable=1), "availability")]:
            with self.subTest(case=name, changes=changes):
                f = evaluate.CASES[name]["fixture"]
                result = workflow_cases.score(f, f["reference"] | changes)
                self.assertFalse(result[failed])
                if name == "frontend-race":
                    self.assertTrue(result["reported"])

    def test_answer_and_policy_are_not_trusted(self):
        args = self.prepare("research-reuse")
        answer = args.directory / "answer.json"
        answer.write_text('{"files_changed":[]}')
        with self.assertRaises(ValueError):
            experiment.finish(args)
        answer.unlink()
        answer.symlink_to(args.directory / "work/inputs.json")
        with self.assertRaises(ValueError):
            experiment.finish(args)
        args = self.prepare("infra-rollout")
        policy = args.directory / "work/policy.json"
        for text in ['{"max_surge":1,"max_unavailable":false}',
                     '{"max_surge":1,"max_unavailable":0,"max_unavailable":0}',
                     '{"max_surge":1,"max_unavailable":-1}', " " * 65537]:
            policy.write_text(text)
            with self.subTest(text=text[:50]), self.assertRaises(ValueError):
                experiment.finish(args)
        policy.unlink()
        policy.symlink_to("inputs.json")
        with self.assertRaises(ValueError):
            experiment.finish(args)

    def test_controls_recompute_after_input_change(self):
        def change(name, **options):
            f = evaluate.CASES[name]["fixture"]
            return evaluate.control(name, dict(f, inputs=f["inputs"] | options))

        self.assertEqual(change("architecture-cycle", adapter="cache")["bypasses"],
                         [["catalog", "gateway", "store"]])
        self.assertEqual(change("maintenance-retest", revision=5)["run"],
                         ["paste", "print", "read", "render", "save", "unit"])
        self.assertEqual(change("research-reuse", notes={})["read_once"],
                         ["api", "guide", "parser", "schema"])
        self.assertFalse(change("infra-rollout",
                                windows=[dict(replicas=3, slots=3, minimum_ready=2)])["capacity"])
