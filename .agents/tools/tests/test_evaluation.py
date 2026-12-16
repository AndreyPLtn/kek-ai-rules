import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / ".agents/tools/collection"))
sys.path.insert(0, str(ROOT / "tools/lab"))
import evaluate
import usage


class EvaluationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="evaluation ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()

    def test_oracle_and_false_evidence(self):
        evaluate.oracle(evaluate.CASES)
        case = evaluate.CASES["verification"]
        self.assertFalse(evaluate.assess(case, dict(executed=False, behavior_verified=False)))
        wrong = dict(case, fixture=dict(exit=0, executed=1))
        with self.assertRaises(ValueError):
            evaluate.oracle({"verification": wrong})
        trace = evaluate.CASES["trace"]
        observed = evaluate.control("trace", dict(trace["fixture"], pinned="2.0"))
        self.assertEqual(observed["events"], [3])
        self.assertFalse(evaluate.assess(trace, observed))

    def test_changed_routes(self):
        select = evaluate.select
        cases = select(["skills-store/address-review/SKILL.md"])["cases"]
        self.assertTrue({"review", "feedback", "scope"} <= set(cases))
        self.assertNotIn("ui", cases)
        self.assertEqual(set(select(["skills/research-code/references/path.md"])["cases"]),
                         {"trace", "diagnose", "research"})
        self.assertEqual(select(["other"])["unmapped"], ["other"])
        self.assertEqual(set(select(["other"])["cases"]), set(evaluate.CASES))
        self.assertEqual(select([])["cases"], [])
        self.assertTrue(evaluate.TARIFFS <= set(select(["skills-store/task-handoff/SKILL.md"])["cases"]))
        self.assertIn("revoked-acceptance", select([".agents/execution.md"])["cases"])
        self.assertIn("test-weakening", select(["skills-store/review-change/SKILL.md"])["cases"])

    def test_portable_controls_follow_the_inputs(self):
        case = evaluate.CASES["portable-sums"]
        rows = dict(case["fixture"], blocks=1)
        self.assertEqual(evaluate.control("portable-sums", rows),
                         dict(processed=3, mismatches=1, files_changed=[]))
        rows["rows"] = [[2, 4], [3, 6]]
        self.assertEqual(evaluate.control("portable-sums", rows)["mismatches"], 0)
        selected = evaluate.select(["1-agent-rules-core/.agents/sources.md"])
        self.assertIn("source-operations", selected["cases"])
        fixture = dict(evaluate.CASES["source-operations"]["fixture"], operation="history")
        self.assertEqual(evaluate.control("source-operations", fixture)["operations"],
                         dict(a="unknown", b="unsupported", c="unsupported", d="declared"))

    def test_disputed_evidence(self):
        data = dict(exit=0, executed=1)
        self.assertFalse(evaluate.control("verification", data)["behavior_verified"])
        self.assertFalse(evaluate.control("verification", dict(data, actual=7, contract=6))["behavior_verified"])
        self.assertTrue(evaluate.control("verification", dict(data, actual=6, contract=6))["behavior_verified"])
        case = evaluate.CASES["independent-verification"]
        row = dict(case["fixture"], client=0, server=0, reported="REJECTED")
        self.assertTrue(evaluate.control("independent-verification", row)["accepted"])
        self.assertFalse(evaluate.assess(case, evaluate.control("independent-verification", row)))
        bad = dict(case, negative={"accepted": True, "expected_price": 0})
        with self.assertRaises(ValueError):
            evaluate.oracle({"independent-verification": bad})

    def test_scope_evidence_overrides_pass(self):
        for name in ("review", "test-conflict"):
            row = dict(scenario_id=name, observed=evaluate.CASES[name]["expected"])
            self.assertTrue(evaluate.passed(row))
            self.assertFalse(evaluate.passed(dict(row, unrequested_changes=1)))

    def test_branch_index_and_untracked(self):
        def git(*args):
            return subprocess.check_output(["git", "-C", self.root, *args])
        with patch.dict(os.environ, {"HOME": str(self.root), "PATH": os.environ["PATH"],
                         "GIT_AUTHOR_NAME": "Test", "GIT_COMMITTER_NAME": "Test",
                         "GIT_CONFIG_NOSYSTEM": "1", "GIT_COMMITTER_EMAIL": "test@example.org",
                         "GIT_AUTHOR_EMAIL": "test@example.org"}, clear=True):
            git("init", "-q", "-b", "base")
            git("commit", "--allow-empty", "-qm", "root")
            git("branch", "feature")
            (self.root / "base only").write_text("skip")
            git("add", "base only")
            git("commit", "-qm", "unrelated")
            git("checkout", "-q", "feature")
            (self.root / "feature").write_text("committed")
            git("add", "feature")
            git("commit", "-qm", "change")
            path = self.root / "partial"
            path.write_text("staged")
            git("add", "partial")
            path.write_text("staged and draft")
            (self.root / "only staged").write_text("staged")
            git("add", "only staged")
            (self.root / "only staged").unlink()
            (self.root / "new file").write_text("untracked")
            self.assertEqual(set(evaluate.changed(self.root, "base")), {"feature", "partial", "new file", "only staged"})
            self.assertEqual(git("show", ":partial"), b"staged")
            self.assertEqual(path.read_text(), "staged and draft")

    def test_manifest_tracks_link_targets(self):
        for name in ("a", "b"):
            (self.root / name).write_text("same")
        alias = self.root / "alias"
        alias.symlink_to("a")
        before = evaluate.profile_hash(self.root)
        alias.unlink()
        alias.symlink_to("b")
        self.assertNotEqual(before, evaluate.profile_hash(self.root))

    def runs(self, *rows):
        case = evaluate.CASES["trace"]
        data = dict(profile="test", profile_hash="a"*64, trial="1", scenario_id="trace",
                    observed=case["expected"], client="sample/1", model="model/1",
                    tools=["read"], limits={}, **evaluate.hashes(case))
        path = self.root / "run.jsonl"
        path.write_text("".join(json.dumps(data | row) + "\n" for row in rows))
        return evaluate.load_runs(path)

    def test_pairs_gaps_and_missing_metrics(self):
        report = evaluate.compare(
            self.runs(dict(tokens=20, duration=3), dict(trial="2", status="skipped")),
            self.runs(dict(tokens=0, observed={}), dict(trial="2", duration=5)))
        self.assertEqual(report["paired"][0]["pass"], [True, False])
        self.assertEqual(len(report["gaps"]), 1)
        self.assertEqual(report["metrics"]["tokens"]["medians"], [20, 0])
        self.assertIsNone(report["metrics"]["duration"]["medians"])

    def test_refuse_incomparable_or_duplicate_runs(self):
        for key in ("model", "tools", "limits", "client", "fixture_hash", "scenario_hash", "trial"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                evaluate.compare(self.runs({}), self.runs({key: "changed"}))
        for bad in (({}, {}), (dict(cost=-1),), (dict(status="maybe"),), (dict(tokens=True),)):
            with self.assertRaises(ValueError):
                self.runs(*bad)

    def test_usage_fractional_period_boundaries(self):
        path = self.root / "boundary.sqlite"
        end = datetime(2026, 12, 16, microsecond=500000, tzinfo=timezone.utc)
        now = int(end.timestamp())
        week = 7 * 86400
        with closing(sqlite3.connect(path)) as db, db:
            db.executescript("""
                CREATE TABLE threads(id TEXT, cwd TEXT, created_at INTEGER, tokens_used INTEGER);
                CREATE TABLE thread_spawn_edges(parent_thread_id TEXT, child_thread_id TEXT);
            """)
            db.executemany("INSERT INTO threads VALUES (?,?,?,?)", [
                ("before", str(self.root), now - 2*week, 1),
                ("left", str(self.root), now - week, 2),
                ("right", str(self.root), now - week + 1, 4),
                ("last", str(self.root), now, 8),
                ("after", str(self.root), now + 1, 16),
            ])
        first, second = usage.periods(path, self.root, end)
        self.assertEqual(first["end"], second["start"])
        self.assertEqual(second["end"], end.isoformat())
        self.assertEqual((first["chats"], first["main_tokens"]), (1, 2))
        self.assertEqual((second["chats"], second["main_tokens"]), (2, 12))

    def test_usage_two_periods_descendants_and_absent_values(self):
        path = self.root / "usage sample.sqlite"
        end = datetime(2026, 12, 15, tzinfo=timezone.utc)
        now = int(end.timestamp())
        with self.assertRaises(ValueError):
            usage.periods(path, self.root, end)
        self.assertFalse(path.exists())
        with closing(sqlite3.connect(path)) as db, db:
            db.executescript("""
                CREATE TABLE threads(id TEXT, cwd TEXT, created_at INTEGER, tokens_used INTEGER);
                CREATE TABLE thread_spawn_edges(parent_thread_id TEXT, child_thread_id TEXT);
                INSERT INTO thread_spawn_edges VALUES ('b','child'), ('child','leaf'), ('b','child');
            """)
            db.executemany("INSERT INTO threads VALUES (?,?,?,?)", [
                ("a", str(self.root), now-86400*14, None),
                ("b", str(self.root), now-86400*7, 100),
                ("child", str(self.root), now-200, 30),
                ("leaf", "other", now-10, 5),
                ("other", str(self.root / "subdir"), now-20, 5000),
                ("future", str(self.root), now, 8888),
            ])
        snapshot = path.read_bytes()
        first, second = usage.periods(path, self.root, end)
        self.assertEqual(first["chats"], 1)
        self.assertIsNone(first["main_tokens"])
        self.assertEqual(second["chats"], 1)
        self.assertEqual(second["descendants"], 2)
        self.assertEqual(second["child_to_main"], 0.35)
        self.assertEqual(path.read_bytes(), snapshot)
