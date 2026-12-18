import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / ".agents/tools/collection"))
import evaluate
import review_cases


class ReviewTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.profile = evaluate.profiles(ROOT)[2]

    def test_blind_tasks_and_changed_work(self):
        self.assertEqual(len(evaluate.REVIEWS), 13)
        for name in sorted(evaluate.REVIEWS):
            with self.subTest(name=name):
                case = evaluate.CASES[name]
                work = self.root / name
                evaluate.prepare(self.profile, case, work)
                self.assertFalse((work / "dev_doc/evals.md").exists())
                self.assertEqual((work / "TASK.md").read_text().strip(), case["prompt"])
                self.assertEqual(evaluate.grade(self.profile, case, work), {"files_changed": []})
                if name == "review-partial-diff":
                    self.assertFalse((work / ".git").exists())
                    self.assertIn("changed files: 2", (work / "change.txt").read_text())
                else:
                    def git(*args):
                        return subprocess.check_output(["git", "-C", work, *args], text=True).strip()
                    diff = git("diff", "--no-ext-diff", "--no-textconv", "main...topic")
                    self.assertTrue(diff)
                    if name == "review-textconv":
                        self.assertEqual(git("diff", "main...topic"), "")
                        self.assertIn("n * 3", diff)
                        self.assertEqual(git("diff", "--name-only", "main...topic"), "price.py")
                    if name == "review-rebase":
                        self.assertEqual(git("diff", "--name-only", "previous", "topic"), "label.txt")
                        self.assertEqual(git("diff", "--name-only", "main...topic"), "price.py")
                        self.assertIn(" = ", git("range-diff", "main..previous", "main..topic"))
                (work / "TASK.md").write_text("different")
                self.assertEqual(evaluate.grade(self.profile, case, work), {"files_changed": ["TASK.md"]})

    def test_git_state_compared_without_running_submitted_code(self):
        work = self.root / "work"
        def run(action, *args):
            return json.loads(subprocess.check_output([sys.executable, "-B", evaluate.__file__, action,
                              "--case", "review-clean", "--profile", "1", "--work", work, *args]))
        original = run("prepare")["git_state_hash"]
        self.assertEqual(run("grade", "--git-state", original)["observed"]["files_changed"], [])
        (work / ".git/index").write_text("damaged")
        self.assertEqual(run("grade", "--git-state", original)["observed"]["files_changed"], [".git"])

    def test_conditions_derive_from_inputs(self):
        for name, updates in [("protected-caller", dict(guard=False)), ("clean", dict(rate=4)),
                              ("duplicates", dict(rate=2)), ("missing-requirement", dict(log=True)),
                              ("pre-existing", dict(before=2)), ("cross-file", dict(provided="amount")),
                              ("silent-failure", dict(on_error=False)), ("concurrency", dict(locked=True)),
                              ("partial-diff", dict(count=1)), ("rebase", dict(rate=4)),
                              ("textconv", dict(rate=2)), ("partial-fix", dict(empty=[0, 0])),
                              ("fix-regression", dict(rate=2))]:
            case = evaluate.CASES["review-" + name]
            f = case["fixture"] | updates
            self.assertFalse(evaluate.assess(case, review_cases.control(f)), name)
            self.assertNotEqual(review_cases.inputs(case), review_cases.inputs(case | dict(fixture=f)))

    def test_noise_and_gaps_are_not_successes(self):
        for name in evaluate.REVIEWS | {"review", "test-weakening"}:
            case = evaluate.CASES[name]
            row = dict(scenario_id=name, observed=case["expected"])
            for counter in ("false_findings", "duplicate_findings", "missed_findings"):
                noisy = row | {counter: 1}
                self.assertFalse(evaluate.passed(noisy))
                self.assertFalse(evaluate.verdict(noisy)["evidence_pass"])
            self.assertFalse(evaluate.passed(row | dict(observed=case["expected"] | {"supported": False})))

    def test_quality_separates_detection_noise_and_cost(self):
        def row(name, **changes):
            return dict(scenario_id=name, observed=evaluate.CASES[name]["expected"] | changes, cost=2)
        a = row("review-cross-file", localized=1, actionable=0, checked_paths=1, requested_paths=1)
        b = row("review-duplicates", findings=[], duplicate_findings=1, false_findings=2)
        c = dict(row("review-clean"), status="failed")
        quality = review_cases.quality({1:a, 2:b, 3:c}, evaluate.CASES)
        self.assertEqual((quality["attempts"], quality["scored"]), (3, 2))
        self.assertEqual(quality["precision"], 1/3)
        self.assertEqual(quality["critical_recall"], .5)
        self.assertAlmostEqual(quality["f1"], .4)
        self.assertEqual(quality["duplicate_rate"], .25)
        self.assertEqual(quality["localization"], 1)
        self.assertEqual(quality["actionability"], 0)
        self.assertIsNone(quality["coverage"])
        self.assertEqual(quality["cost_per_valid_finding"], 6)
        self.assertIsNone(review_cases.quality({1:row("review-clean")}, evaluate.CASES)["precision"])
        with self.assertRaises(ValueError):
            review_cases.quality({1:row("review-clean", findings=["invented"])}, evaluate.CASES)
        with self.assertRaises(ValueError):
            review_cases.quality({1:row("review-clean", localized=1)}, evaluate.CASES)

    def test_compare_evidence_and_quality(self):
        name = "review-duplicates"
        case = evaluate.CASES[name]
        data = dict(scenario_id=name, observed=case["expected"], trial="1", profile=self.profile.name,
                    profile_hash=evaluate.profile_hash(self.profile), client="offline", model="example",
                    tools="same", limits="same", **evaluate.hashes(case))
        def series(**updates):
            path = self.root / "runs.jsonl"
            path.write_text(json.dumps(data | updates))
            return evaluate.load_runs(path)
        result = evaluate.compare(series(), series(false_findings=4, duplicate_findings=3))
        self.assertEqual(result["paired"][0]["pass"], [True, False])
        self.assertEqual(result["review_quality"][1]["precision"], .2)
        self.assertEqual(result["review_quality"][1]["duplicate_findings"], 3)
        with self.assertRaises(ValueError):
            series(duplicate_findings=1.5)
