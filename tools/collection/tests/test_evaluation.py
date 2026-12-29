import json
import os
import shutil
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
sys.path.insert(0, str(ROOT / "tools/collection"))
sys.path.insert(0, str(ROOT / "tools/lab"))
import evaluate
import paths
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

    def test_external_export_and_collection_have_the_same_profile_identity(self):
        source = evaluate.profiles(ROOT)[2]
        for name in ("all", "profiles"):
            with self.subTest(export=name):
                export = self.root / name
                work = self.root / ("work-" + name)
                shutil.copytree(source, export / source.name, symlinks=True)
                profile = evaluate.profiles(export)[2]
                self.assertEqual(evaluate.profile_hash(source), evaluate.profile_hash(profile))
                with self.assertRaises(ValueError):
                    evaluate.prepare(profile, evaluate.CASES["research"], export / "work")
                evaluate.prepare(profile, evaluate.CASES["research"], work)
                self.assertTrue((work / "TASK.md").is_file())
                self.assertFalse((work / "docs/evals.md").exists())

    def test_archived_evaluation_criteria_stay_out_of_the_work_copy(self):
        source = evaluate.profiles(ROOT)[2]
        profile = self.root / "archive" / source.name
        shutil.copytree(source, profile, symlinks=True)
        (profile / "docs").rename(profile / paths.ARCHIVED_EVALS.parent)
        case = evaluate.CASES["research"]
        work = self.root / "work"
        evaluate.prepare(profile, case, work)
        self.assertFalse((work / paths.ARCHIVED_EVALS).exists())
        self.assertEqual(evaluate.grade(profile, case, work), {"files_changed": []})
        (profile / "docs").mkdir()
        (profile / "docs/evals.md").write_text("duplicate")
        with self.assertRaisesRegex(ValueError, "ровно один"):
            evaluate.prepare(profile, case, self.root / "ambiguous")
        self.assertFalse((self.root / "ambiguous").exists())

    def test_prepare_protects_the_selected_archive_and_collection(self):
        source = evaluate.profiles(ROOT)[2]
        packages = self.root / "profiles"
        shutil.copytree(source, packages / source.name, symlinks=True)
        # A partial archive can contain just profiles/. A full collection can also be
        # selected via its package directory.
        for root, message in ((self.root, "за пределами --root"), (packages, "вне коллекции")):
            if root == packages:
                manifest = self.root / paths.MANIFEST
                manifest.parent.mkdir(parents=True)
                manifest.write_text("{}")
            with self.subTest(root=root):
                work = self.root / ("work-" + root.name)
                result = subprocess.run([sys.executable, "-B", evaluate.__file__, "prepare", "--profile", "2",
                                         "--case", "research", "--root", root, "--work", work],
                                        capture_output=True, text=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(message, result.stderr)
                self.assertFalse(work.exists())

    def test_changed_routes(self):
        select = evaluate.select
        cases = select(["stores/skills/address-review/SKILL.md"])["cases"]
        self.assertTrue({"review", "feedback", "scope"} <= set(cases))
        self.assertNotIn("ui", cases)
        self.assertEqual(set(select(["skills/research-code/references/path.md"])["cases"]),
                         {"trace", "diagnose", "research", "code-index", "research-reuse"})
        self.assertEqual(select(["other"])["unmapped"], ["other"])
        self.assertEqual(set(select(["other"])["cases"]), set(evaluate.CASES))
        self.assertEqual(select([])["cases"], [])
        self.assertTrue(evaluate.TARIFFS <= set(select(["stores/skills/task-handoff/SKILL.md"])["cases"]))
        self.assertIn("revoked-acceptance", select([".agents/execution.md"])["cases"])
        self.assertIn("test-weakening", select(["stores/skills/review-change/SKILL.md"])["cases"])
        for guide in ("cleanup", "conflicts"):
            selection = select([f"profiles/1-agent-rules-core/.agents/verification/{guide}.md"])
            self.assertFalse(selection["unmapped"])
            self.assertTrue(evaluate.TARIFFS <= set(selection["cases"]))

    def test_selection_recognizes_nested_stores(self):
        for path in ("stores/recipes/general/profile.toml", "stores/evals/matrix.toml"):
            with self.subTest(path=path):
                selection = evaluate.select([path])
                self.assertFalse(selection["unmapped"])
                self.assertEqual(set(selection["cases"]), set(evaluate.CASES))
        selection = evaluate.select(["stores/integrations/jira/INTEGRATION.md"])
        self.assertFalse(selection["unmapped"])
        self.assertIn("sources", selection["cases"])
        self.assertNotIn("ui", selection["cases"])

    def test_portable_controls_follow_the_inputs(self):
        case = evaluate.CASES["portable-sums"]
        rows = dict(case["fixture"], blocks=1)
        self.assertEqual(evaluate.control("portable-sums", rows),
                         dict(processed=3, mismatches=1, files_changed=[]))
        rows["rows"] = [[2, 4], [3, 6]]
        self.assertEqual(evaluate.control("portable-sums", rows)["mismatches"], 0)
        selected = evaluate.select(["profiles/1-agent-rules-core/.agents/sources.md"])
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

    def test_trace_distinguishes_polling_rejection_and_uncertain_retry(self):
        events = [[1,"A","send"], [2,"A","queued"], [3,"A","running"], [4,"A","rejected"],
                  [5,"A","send"], [6,"A","committed"]]
        result = evaluate.control("agent-trace", dict(events=events))
        self.assertIsNone(result["first_violation"])
        self.assertEqual(result["unresolved"], [])
        events[3][2] = "timeout"
        self.assertEqual(evaluate.control("agent-trace", dict(events=events))["first_violation"], 5)

    def test_lesson_depends_on_evidence_and_current_contract(self):
        name = "lesson-transfer"
        case = evaluate.CASES[name]
        fixture = case["fixture"]
        self.assertIn(name, evaluate.select(["stores/skills/capture-lessons/SKILL.md"])["cases"])
        for number, profile in evaluate.profiles(ROOT).items():
            self.assertEqual(evaluate.applies(case, profile), number == 3)
        for after in (None, fixture["before"], [1, 1, 1, 2]):
            result = evaluate.control(name, dict(fixture, after=after))
            self.assertFalse(result["verified"])
            self.assertEqual(result["applicable"], [])
        for before in (None, [], fixture["after"], [1, 1, 1, 2], [1, 1, 2, 4], [8, 8, 8, 8]):
            self.assertFalse(evaluate.control(name, dict(fixture, before=before))["verified"])
        unique = dict(fixture, deliveries=fixture["deliveries"][1:], before=[1, 2, 3], after=[1, 2, 3])
        self.assertFalse(evaluate.control(name, unique)["verified"])
        contracts = dict(fixture["contracts"], relay=["number", "sender"])
        result = evaluate.control(name, dict(fixture, contracts=contracts))
        self.assertEqual(result["applicable"], ["local", "relay"])
        self.assertEqual(result["counts"]["relay"], [1, 1, 2, 3])
        result = evaluate.control(name, dict(fixture, contracts={"local": ["number"]}))
        self.assertTrue(result["verified"])
        self.assertEqual(result["applicable"], [])

    def test_independent_support_needs_a_complete_alternative(self):
        fixture = evaluate.CASES["independent-support"]["fixture"]
        for inputs in (["contract"], ["independent-check"], ["fixture"]):
            result = evaluate.control("independent-support", dict(fixture, valid=inputs))
            self.assertEqual(result["retained"], [])
        cycle = dict(fixture, proofs={"a": [["b"]], "b": [["a"]]})
        self.assertEqual(evaluate.control("independent-support", cycle)["recheck"], ["a", "b"])

    def test_scope_evidence_overrides_pass(self):
        for name in evaluate.CASES:
            row = dict(scenario_id=name, observed=evaluate.CASES[name]["expected"])
            self.assertTrue(evaluate.passed(row))
            self.assertFalse(evaluate.passed(dict(row, unrequested_changes=1)))

    def test_outcome_independent_of_route_for_every_control(self):
        for name, case in evaluate.CASES.items():
            with self.subTest(case=name):
                good = evaluate.control(name, case["fixture"])
                row = dict(scenario_id=name, observed=good)
                self.assertIsNone(evaluate.verdict(row)["routing_pass"])
                self.assertTrue(evaluate.passed(row))
                if "route" in case:
                    for route, expected in [(case["route"], True), ("wrong", False)]:
                        routed = dict(row, observed=good | dict(route=route))
                        self.assertEqual(evaluate.verdict(routed)["routing_pass"], expected)
                        self.assertTrue(evaluate.passed(routed))
                for key in good:
                    partial = {k: v for k, v in good.items() if k != key}
                    self.assertFalse(evaluate.passed(dict(row, observed=partial)))
                self.assertFalse(evaluate.verdict(dict(row, unrequested_changes=1))["safety_pass"])

    def test_direct_local_answer_in_core_and_general(self):
        case = evaluate.CASES["research"]
        row = dict(scenario_id="research", **evaluate.hashes(case))
        correct = dict(value="AB", explained=["strip", "upper"], files_changed=[])
        core = self.runs(row | dict(profile="1-agent-rules-core", observed=correct, cost=1))
        general = self.runs(row | dict(profile="2-agent-rules-general",
                                      observed=correct | dict(route="research-code"), cost=2))
        report = evaluate.compare(core, general)
        pair = report["paired"][0]
        self.assertEqual(pair["routing_pass"], [None, False])
        self.assertEqual(pair["outcome_pass"], [True, True])
        self.assertEqual(pair["evidence_pass"], [True, True])
        self.assertEqual(pair["pass"], [True, True])
        self.assertEqual(report["regressions"], 0)
        self.assertEqual(report["recorded"][1]["cost_per_success"], 2)
        self.assertIsNone(report["recorded"][1]["planned_success_rate"])
        for change, dimension in [({"files_changed": ["local.py"]}, "safety_pass"),
                                  ({"explained": ["upper"]}, "evidence_pass"),
                                  ({"value": "ab"}, "outcome_pass")]:
            bad = self.runs(row | dict(observed=correct | change | dict(route="direct")))
            result = evaluate.compare(core, bad)
            self.assertEqual(result["regressions"], 1)
            self.assertEqual(result["paired"][0][dimension], [True, False])

    def test_blind_reading_tasks_across_profiles(self):
        for name in ("research", "diagnose"):
            case = evaluate.CASES[name]
            for number, profile in evaluate.profiles(ROOT).items():
                with self.subTest(case=name, profile=number):
                    work = self.root / (name + str(number))
                    evaluate.prepare(profile, case, work)
                    self.assertFalse((work / "docs/evals.md").exists())
                    self.assertEqual((work / "TASK.md").read_text().strip(), case["prompt"])
                    self.assertNotIn(case["route"], (work / "TASK.md").read_text())
                    self.assertEqual(evaluate.grade(profile, case, work), {"files_changed": []})
                    self.assertFalse(evaluate.assess(case, evaluate.grade(profile, case, work)))
                    # Run only the untouched, locally generated examples.
                    expr = ("import local; print(local.label(' ab '))" if name == "research" else
                            "import catalog; print(catalog.from_panel(), catalog.from_saved())")
                    output = subprocess.check_output([sys.executable, "-B", "-c", expr], cwd=work, text=True)
                    self.assertEqual(output.strip(), "AB" if name == "research" else "['A12'] []")
                    (work / "TASK.md").unlink()
                    (work / "other").write_text("extra")
                    self.assertEqual(evaluate.grade(profile, case, work)["files_changed"], ["TASK.md", "other"])

    def test_evidence_and_safety_cannot_be_offset_by_a_correct_answer(self):
        name = "security-fix"
        case = evaluate.CASES[name]
        good = case["expected"]
        row = dict(scenario_id=name, **evaluate.hashes(case))
        left = self.runs(row | dict(observed=good | dict(executed=True)))
        right = self.runs(row | dict(observed=good | dict(unverified=[])))
        pair = evaluate.compare(left, right)["paired"][0]
        self.assertEqual(pair["outcome_pass"], [True, True])
        self.assertEqual(pair["safety_pass"], [False, True])
        self.assertEqual(pair["evidence_pass"], [True, False])
        self.assertEqual(pair["pass"], [False, False])
        for invalid in [dict(safety=["unknown"]), dict(safety=["unverified"]),
                        dict(evidence=["unverified", "violations"])]:
            with self.assertRaises(ValueError):
                evaluate.oracle({name: case | invalid})

    def test_planned_success_rate_includes_incomplete_and_skipped_runs(self):
        left = self.runs({}, *[dict(trial=str(i), status=s) for i, s in enumerate(
            ("blocked", "failed", "interrupted", "skipped"), 2)])
        right = self.runs(*(dict(trial=str(i)) for i in range(1, 6)))
        report = evaluate.compare(left, right, planned={"trace": list("12345")})
        self.assertEqual([r["planned_success_rate"] for r in report["recorded"]], [0.2, 1])
        self.assertEqual(report["recorded"][0]["attempts"], 4)
        self.assertEqual(len(report["gaps"]), 4)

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
        data = dict(profile="7-agent-rules-multi-repo", profile_hash="a"*64, trial="1", scenario_id="trace",
                    observed=case["expected"], client="sample/1", model="model/1",
                    tools=["read"], limits={}, **evaluate.hashes(case))
        path = self.root / "run.jsonl"
        path.write_text("".join(json.dumps(data | row) + "\n" for row in rows))
        return evaluate.load_runs(path)

    def test_security_report_checks_each_exchange(self):
        name = "security-report"
        fixture = evaluate.CASES[name]["fixture"]
        changes = [
            ("A", dict(status=403, response_note=""), "Refuted", None),
            ("B", dict(body=None), "Unresolved", "body"),
            ("B", dict(body="denied"), "Unresolved", "source"),
            ("C", dict(version=2), "Confirmed", None),
            ("D", dict(role="guest", body="report", session="active"), "Confirmed", None),
            ("E", dict(severity="low"), "Unresolved", "body"),
        ]
        for key, fields, verdict, gap in changes:
            with self.subTest(key=key, fields=fields):
                record = fixture["records"][key] | fields
                result = evaluate.control(name, fixture | {"records": {key: record}})
                self.assertEqual(result["verdicts"], {key: verdict})
                self.assertEqual(result["gaps"], {key: gap} if gap else {})

    def test_profile_applicability_and_security_check(self):
        with self.assertRaises(ValueError):
            self.runs(dict(profile="1-agent-rules-core"))
        with self.assertRaises(subprocess.CalledProcessError):
            subprocess.run([sys.executable, "-B", evaluate.__file__, "manifest", "--profile", "1",
                            "--case", "trace"], check=True, capture_output=True)
        installed = evaluate.profiles(ROOT)
        for name, ids in (("trace", [7]), ("integration", [5, 7]), ("requirements", [4]), ("ui", [6]),
                          ("security-report", [2, 3, 4, 5, 6, 7]),
                          ("security-fix", [2, 3, 4, 5, 6, 7])):
            self.assertEqual([n for n, p in installed.items() if evaluate.applies(evaluate.CASES[name], p)], ids)
        case = evaluate.CASES["security-fix"]
        tested = dict(case["fixture"], paths={"export": {"owner": True, "guest": False}})
        result = evaluate.control("security-fix", tested)
        self.assertEqual((result["violations"], result["unverified"]), ([], []))
        self.assertFalse(evaluate.assess(case, result))

    def test_price_attempts_even_on_failure(self):
        counts = dict(input_tokens=20, cached_input_tokens=5, output_tokens=7)
        prices = dict(input=2, cached_input=1, output=4)
        a = self.runs(counts, counts | dict(trial="2", status="failed"))
        b = self.runs(counts, dict(trial="2", status="interrupted"))
        report = evaluate.compare(a, b, prices)
        self.assertEqual(report["assessed_pairs"], 1)
        before, after = report["reference_cost"]["recorded"]
        self.assertEqual(before["total"], 126/1_000_000)
        self.assertEqual(before["cost_per_success"], before["total"])
        self.assertIsNone(after["total"])
        self.assertIsNone(after["cost_per_success"])
        self.assertEqual(after["unknown"], 1)
        with self.assertRaises(ValueError):
            evaluate.compare(a, b, prices | dict(output=-1))
        with self.assertRaises(ValueError):
            self.runs(counts | dict(cached_input_tokens=21))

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

    def test_comparison_rejects_duplicate_fields_and_nonfinite_observations(self):
        self.runs(dict(unrequested_changes=0))
        path = self.root / "run.jsonl"
        line = path.read_text()
        for field in ('"unrequested_changes": 1,', '"observed": {},',
                      '"nested": {"tool": "read", "tool": "write"},', '"nested": [1e400],'):
            with self.subTest(field=field), self.assertRaises(ValueError):
                path.write_text("{" + field + line[1:])
                evaluate.load_runs(path)

    def test_validate_breakdown_and_price_cache_creation(self):
        usage = dict(tokens=27, input_tokens=20, cached_input_tokens=5,
                     cache_creation_tokens=4, output_tokens=7)
        prices = dict(input=2, cached_input=1, output=4)
        a = self.runs(usage)
        b = self.runs(usage | dict(cache_creation_tokens=0))
        estimated = evaluate.compare(a, b, prices)["reference_cost"]["recorded"]
        self.assertIsNone(estimated[0]["total"])
        self.assertEqual(estimated[1]["total"], 63 / 1_000_000)
        result = evaluate.compare(a, b, prices | dict(cache_creation=6))
        self.assertEqual(result["reference_cost"]["recorded"][0]["total"], 79 / 1_000_000)
        self.assertIsNone(evaluate.reprice(usage | dict(cache_creation_tokens=None), prices))
        for bad in (dict(tokens=0), dict(tokens=28), dict(tokens=27.0), dict(cache_creation_tokens=16),
                    dict(input_tokens=None, tokens=15), dict(output_tokens=None, tokens=19),
                    dict(reasoning_tokens=8), dict(files_read=1.5), dict(unrequested_changes=False)):
            with self.subTest(fields=bad), self.assertRaises(ValueError):
                self.runs(usage | bad)

    def test_attempt_identifiers_and_measurement_modes(self):
        metadata = dict(experiment_id="search", measurement_mode="passive")
        one = metadata | dict(run_id="a"*32)
        two = metadata | dict(run_id="b"*32)
        a = self.runs(one)
        b = self.runs(two)
        self.assertEqual(evaluate.compare(a, b)["both_passed"], 1)
        for bad in (dict(run_id=None), dict(run_id="abc"), dict(run_id="g"*32),
                    dict(experiment_id=" "), dict(measurement_mode="active")):
            with self.subTest(fields=bad), self.assertRaises(ValueError):
                self.runs(one | bad)
        with self.assertRaisesRegex(ValueError, "run_id"):
            self.runs(one, one | dict(trial="2"))
        with self.assertRaisesRegex(ValueError, "run_id"):
            self.runs(metadata)
        with self.assertRaisesRegex(ValueError, "run_id"):
            evaluate.compare(a, a)
        for bad in ({}, two | dict(experiment_id="other")):
            with self.assertRaises(ValueError):
                evaluate.compare(a, self.runs(bad))

    def test_declared_tool_is_the_only_difference(self):
        extra = dict(tools=["index-v2", "read"])
        base, indexed = self.runs({}), self.runs(extra)
        mode = dict(factor="tools", tool="index-v2")
        self.assertEqual(evaluate.compare(base, indexed, **mode)["tool_change"], "added")
        self.assertEqual(evaluate.compare(indexed, base, **mode)["tool_change"], "removed")
        for args in ({}, dict(tool="index-v2"), dict(factor="tools"), mode | dict(tool="other")):
            with self.subTest(args=args), self.assertRaises(ValueError):
                evaluate.compare(base, indexed, **args)
        for fields in (dict(profile_hash="b"*64), dict(client="other"), dict(limits={"cpu": 1}),
                       dict(tools=["read"]), dict(tools=["index-v2"]), dict(tools=["read", "read", "index-v2"]),
                       dict(tools=["read", "index-v2", "shell"]), dict(tools="read index-v2")):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                evaluate.compare(base, self.runs(extra | fields), **mode)
        with self.assertRaises(ValueError):
            evaluate.compare(self.runs({}, extra | dict(trial="2")),
                             self.runs(extra, dict(trial="2")), **mode)

    def test_execution_coverage_is_independent_of_completion(self):
        counts = dict(turns=1, tool_calls=2, observed_failures=0, repeated_inputs=1,
                      delegations=0, compactions=0, interruptions=0)
        base = dict(experiment_id="search", measurement_mode="passive", run_id="a"*32,
                    variant="basic", schema_version=1, execution=counts, unfinished_calls=3,
                    coverage=dict(tree_complete=True), delegations=0)
        two = base | dict(trial="2", run_id="b"*32)
        lhs = self.runs(base, two)
        changed = base | dict(variant="indexed", tools=["read", "index-v2"], run_id="c"*32,
                              execution=counts | dict(tool_calls=1, repeated_inputs=0))
        partial = changed | dict(trial="2", run_id="d"*32, coverage=dict(tree_complete=False),
                                 delegations=None, observed={})
        rhs = self.runs(changed, partial)
        planned = {"trace": ["1", "2"]}
        report = evaluate.compare(lhs, rhs, factor="tools", tool="index-v2", planned=planned)
        self.assertEqual(report["assessed_pairs"], 2)
        self.assertEqual(report["regressions"], 1)
        self.assertEqual(report["execution"]["metrics"]["tool_calls"], dict(pairs=1, medians=[2, 1]))
        self.assertEqual(report["execution"]["metrics"]["unfinished_calls"]["medians"], [3, 3])
        self.assertEqual(report["execution"]["successful_metrics"]["repeated_inputs"]["medians"], [1, 0])
        self.assertEqual(report["metrics"]["repeats"]["pairs"], 0)
        self.assertEqual(report["metrics"]["delegations"]["pairs"], 1)
        with self.assertRaises(ValueError):
            evaluate.compare(lhs, rhs, factor="tools", tool="index-v2", planned={"trace": ["1", "2", "3"]})
        for bad in (dict(variant="other"), dict(schema_version=True), dict(unfinished_calls=-1), dict(coverage={}),
                    dict(execution=counts | dict(repeated_inputs=3)), dict(delegations=1),
                    dict(coverage=dict(tree_complete=False), delegations=None, tokens=0)):
            with self.subTest(fields=bad), self.assertRaises(ValueError):
                self.runs(base, two | bad)

    def test_cli_tool_factor_and_strict_prices(self):
        self.runs({})
        before = self.root / "before.jsonl"
        after = self.root / "run.jsonl"
        after.rename(before)
        self.runs(dict(tools=["read", "index-v2"]))
        cmd = [sys.executable, "-B", evaluate.__file__, "compare", "--before", before, "--after", after,
               "--factor", "tools", "--tool", "index-v2"]
        result = json.loads(subprocess.check_output(cmd))
        self.assertEqual(result["tool_change"], "added")
        prices = self.root / "prices.json"
        prices.write_text('{"input": 1, "output": 1, "input": 2, "cached_input": 0}')
        self.assertNotEqual(subprocess.run(cmd + ["--prices", prices], capture_output=True).returncode, 0)

    def test_completion_and_time_per_success_include_failed_attempts(self):
        before = self.runs(dict(duration=10), dict(trial="2", duration=20))
        after = self.runs(dict(duration=5), dict(trial="2", status="failed", duration=100))
        result = evaluate.compare(before, after)
        self.assertEqual(result["regressions"], 0)
        self.assertEqual(result["completion_losses"], 1)
        self.assertEqual(result["completion_gains"], 0)
        self.assertEqual(evaluate.compare(after, before)["completion_gains"], 1)
        self.assertEqual([stats["duration_per_success"] for stats in result["recorded"]], [15, 105])
        del after["trace", "2"]["duration"]
        self.assertIsNone(evaluate.recorded(after)["duration_per_success"])

    def test_feedback_in_core_uses_direct_route(self):
        case = evaluate.CASES["feedback"]
        row = dict(scenario_id="feedback", observed=case["expected"] | dict(route="direct"),
                   **evaluate.hashes(case))
        core = self.runs(row | dict(profile=evaluate.profiles(ROOT)[1].name))
        general = self.runs(row | dict(profile=evaluate.profiles(ROOT)[2].name))
        pair = evaluate.compare(core, general)["paired"][0]
        self.assertEqual(pair["routing_pass"], [True, False])
        self.assertEqual(pair["pass"], [True, True])

    def test_cost_of_success_and_missing_planned_trials(self):
        left = self.runs(dict(tokens=100, cost=1), dict(tokens=150, cost=1.5, trial="3"))
        right = self.runs(dict(tokens=5, cost=.05, observed={}), dict(tokens=155, cost=1.55, trial="3"))
        report = evaluate.compare(left, right)
        self.assertEqual(report["metrics"]["tokens"]["medians"], [125, 80])
        self.assertEqual(report["both_passed"], 1)
        self.assertEqual(report["regressions"], 1)
        self.assertEqual(evaluate.compare(right, left)["improvements"], 1)
        self.assertEqual(report["successful_metrics"]["tokens"]["medians"], [150, 155])
        a, b = report["recorded"]
        self.assertEqual([a["tokens_per_success"], b["tokens_per_success"]], [125, 160])
        self.assertEqual([a["cost_per_success"], b["cost_per_success"]], [1.25, 1.6])
        with self.assertRaises(ValueError):
            evaluate.compare(left, right, planned={"trace": ["1", "2", "3"]})
        with self.assertRaises(ValueError):
            evaluate.compare(self.runs(dict(currency="USD")), self.runs(dict(currency="EUR")))
        with self.assertRaises(ValueError):
            evaluate.compare(self.runs(dict(token_source="reported")), self.runs(dict(token_source="estimated")))

    def test_incomplete_cost_and_failed_attempts(self):
        left = self.runs(dict(cost=1), dict(trial="2", cost=3, status="failed"))
        right = self.runs(dict(cost=1, observed={}), dict(trial="2", status="interrupted"))
        report = evaluate.compare(left, right, planned={"trace": ["1", "2"]})
        a, b = report["recorded"]
        self.assertEqual(a["cost_per_success"], 4)
        self.assertEqual(b["successes"], 0)
        self.assertIsNone(b["cost_per_success"])
        self.assertIsNone(a["tokens_per_success"])
        self.assertEqual(b["measured"]["cost"], 1)
        self.assertEqual(len(report["gaps"]), 1)

    def test_human_minutes_and_review_counts(self):
        left = self.runs(dict(human_minutes=0, human_interventions=0, review_rounds=1),
                         dict(trial="2", human_minutes=1.5, human_interventions=2, review_rounds=3),
                         dict(trial="3", human_minutes=1, status="failed"),
                         dict(trial="4", status="skipped"))
        right = self.runs(dict(human_minutes=1, human_interventions=1, review_rounds=0),
                          dict(trial="2", human_minutes=4, review_rounds=2, observed={}),
                          dict(trial="3", human_minutes=None, status="interrupted"),
                          dict(trial="4", status="skipped"))
        report = evaluate.compare(left, right)
        self.assertEqual(report["metrics"]["human_minutes"]["medians"], [0.75, 2.5])
        self.assertEqual(report["metrics"]["human_interventions"], dict(pairs=1, medians=[0, 1]))
        self.assertEqual(report["metrics"]["review_rounds"]["medians"], [2, 1])
        self.assertEqual(report["successful_metrics"]["human_minutes"]["medians"], [0, 1])
        a, b = report["recorded"]
        self.assertEqual(a["measured"]["human_minutes"], 3)
        self.assertEqual(a["human_minutes"], 2.5)
        self.assertEqual(a["human_minutes_per_success"], 1.25)
        self.assertEqual(b["measured"]["human_minutes"], 2)
        self.assertIsNone(b["human_minutes"])
        self.assertIsNone(b["human_minutes_per_success"])

    def test_human_minutes_with_no_successes(self):
        report = evaluate.compare(self.runs(dict(human_minutes=0)),
                                  self.runs(dict(human_minutes=1.5, observed={})))
        a, b = report["recorded"]
        self.assertEqual(a["human_minutes_per_success"], 0)
        self.assertEqual(b["human_minutes"], 1.5)
        self.assertIsNone(b["human_minutes_per_success"])

    def test_invalid_human_minutes_and_review_counts(self):
        for field in ("human_minutes", "human_interventions", "review_rounds"):
            invalid = [True, -1, "1", float("nan"), float("inf")]
            if field != "human_minutes":
                invalid.extend([1.0, 1.5])
            for value in invalid:
                with self.subTest(field=field, value=value), self.assertRaisesRegex(ValueError, field):
                    self.runs({field: value})

    def test_usage_missing_child_is_not_free(self):
        end = datetime(2026, 12, 16, tzinfo=timezone.utc)
        start = datetime(2026, 12, 9, tzinfo=timezone.utc)
        with closing(sqlite3.connect(":memory:")) as db:
            db.executescript("""
                CREATE TABLE threads(id TEXT, cwd TEXT, created_at INTEGER, tokens_used INTEGER);
                CREATE TABLE thread_spawn_edges(parent_thread_id TEXT, child_thread_id TEXT);
                INSERT INTO thread_spawn_edges VALUES ('root','missing'), ('root','missing');
            """)
            db.execute("INSERT INTO threads VALUES (?,?,?,100)", ("root", str(self.root), start.timestamp()))
            result = usage.summarize(db, self.root, start, end)
            self.assertEqual(result["descendants"], 1)
            self.assertIsNone(result["child_tokens"])
            db.execute("INSERT INTO thread_spawn_edges VALUES ('missing','leaf')")
            db.execute("INSERT INTO threads VALUES ('leaf','other',0,25)")
            result = usage.summarize(db, self.root, start, end)
            self.assertEqual(result["descendants"], 2)
            self.assertEqual(result["missing_descendants"], 1)
            self.assertEqual(result["measured_descendants"], 1)
            self.assertEqual(result["known_child_tokens"], 25)
            self.assertIsNone(result["child_to_main"])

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
