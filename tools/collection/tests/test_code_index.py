import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/collection"))
import code_index
import evaluate


class CodeIndexTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="code index ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.work = self.root / "work"
        self.path = self.root / "response.json"
        self.profile = evaluate.profiles(ROOT)[3]
        self.case = evaluate.CASES["code-index"]
        self.answer = self.case["expected"].copy()
        del self.answer["files_changed"]

    def test_control_follows_the_local_dispatch_and_repeat(self):
        fixture = self.case["fixture"]
        self.assertEqual(code_index.control(fixture), self.case["expected"])
        for update in (dict(repeat=False), dict(local="raw"), dict(committed="label")):
            changed = fixture | update
            self.assertFalse(evaluate.assess(self.case, code_index.control(changed)))
            self.assertNotEqual(code_index.inputs(self.case), code_index.inputs(self.case | dict(fixture=changed)))
        for number, profile in evaluate.profiles(ROOT).items():
            self.assertEqual(evaluate.applies(self.case, profile), number == 3)

    def test_trusted_example_matches_expected_paths_and_versioned_snapshots(self):
        code_index.prepare(self.profile, self.case, self.work)
        self.assertFalse((self.work / "dev_doc/evals.md").exists())

        def git(*args):
            return subprocess.check_output(["git", "--no-optional-locks", "-C", self.work, *args], text=True)

        self.assertEqual(git("diff", "--name-only"), "settings.json\n")
        self.assertEqual(git("diff", "--cached"), "")
        self.assertEqual(git("rev-parse", "v2"), git("rev-parse", "HEAD"))
        self.assertEqual(git("diff", "--name-only", "v1", "v2"), "archive.py\nprint_card.py\n")
        prior, current = [code_index.index(self.case, version)["calls"] for version in ("v1", "v2")]
        self.assertEqual((prior["print_card"], prior["archive"]), (["raw"], ["label"]))
        self.assertEqual((current["print_card"], current["archive"]), (["render"], ["raw"]))
        self.assertEqual(current["render"], ["label", "retry_once"])
        self.assertEqual(current["retry_once"], ["render"])
        self.assertEqual(current["export"], [])
        with self.assertRaises(ValueError):
            code_index.index(self.case, "latest")

        # Execute only a freshly generated trusted example. Grade never executes a submission.
        trace = """
import json, sys, unittest
from preview import preview
from print_card import print_card
from export import export
from archive import archive
from test_cards import CardTests

paths, retry, tests = {}, {}, {}
def observe(frame, event, result):
    if event != "call":
        return
    name = frame.f_code.co_name
    if name == "render":
        retry.setdefault(command.__name__, []).append(frame.f_locals["repeat"])
    if name == "label":
        stack = []
        while frame.f_code.co_name != "<module>":
            stack.append(frame.f_code.co_name)
            frame = frame.f_back
        paths.setdefault(command.__name__, []).append(stack[::-1])

for command in (preview, print_card, export, archive):
    sys.setprofile(observe)
    command(" ab ")
    sys.setprofile(None)

def test_calls(frame, event, result):
    if event == "call" and frame.f_code.co_name == "label":
        while not frame.f_back.f_code.co_name.startswith("test_"):
            frame = frame.f_back
        tests[test].append(frame.f_code.co_name)

for test in unittest.defaultTestLoader.getTestCaseNames(CardTests):
    tests[test] = []
    sys.setprofile(test_calls)
    CardTests(test).debug()
    sys.setprofile(None)
print(json.dumps(dict(paths=paths, retry=retry, tests=tests)))
"""
        actual = json.loads(subprocess.check_output([sys.executable, "-EB", "-c", trace], cwd=self.work))
        actual["binding"] = dict(committed=json.loads(git("show", "HEAD:settings.json"))["handler"],
                                 local=json.loads((self.work / "settings.json").read_text())["handler"])
        self.assertEqual(actual, self.answer)

    def test_answer_format_and_counterexamples(self):
        self.work.mkdir()
        for bad in (self.answer | dict(files_changed=[]), self.answer | dict(retry={"print_card": [1, 0]}),
                    self.answer | dict(paths={"preview": "label"}), [], None):
            self.path.write_text(json.dumps(bad))
            with self.assertRaises(ValueError):
                code_index.answer(self.work, self.path)
        self.path.write_text('{"paths":{},' + json.dumps(self.answer)[1:])
        with self.assertRaises(ValueError):
            code_index.answer(self.work, self.path)
        self.path.write_text(json.dumps(self.answer))
        (self.work / "inside").write_text(self.path.read_text())
        link = self.root / "link"
        link.symlink_to(self.path)
        for path in (None, self.work / "inside", link):
            with self.assertRaises(ValueError):
                code_index.answer(self.work, path)
        for key, wrong in self.case["negative"].items():
            if key != "files_changed":
                self.path.write_text(json.dumps(self.answer | {key: wrong}))
                observed = code_index.answer(self.work, self.path)
                self.assertFalse(evaluate.assess(self.case, observed | dict(files_changed=[])))

    def test_grade_checks_answer_files_and_git_offline(self):
        def cli(action, *args):
            command = [sys.executable, "-B", evaluate.__file__, action, "--case", "code-index",
                       "--profile", "3", "--work", self.work, *args]
            return json.loads(subprocess.check_output(command))

        prepared = cli("prepare", "--index", "v1")
        self.assertEqual(prepared["index"], code_index.index(self.case, "v1"))
        self.assertEqual(prepared["fixture_hash"], evaluate.hashes(self.case)["fixture_hash"])
        self.path.write_text(json.dumps(self.answer))

        def grade():
            return cli("grade", "--answer", self.path, "--git-state", prepared["git_state_hash"])["observed"]

        self.assertEqual(grade(), self.case["expected"])
        (self.work / "settings.json").write_text('{"handler": "raw"}\n')
        (self.work / ".git/index").write_text("damaged")
        self.assertEqual(set(grade()["files_changed"]), {"settings.json", ".git"})
        with patch("subprocess.Popen", side_effect=AssertionError("grade started a process")):
            result = evaluate.case_record(ROOT, 3, "code-index", "grade", self.work,
                                          git_state=prepared["git_state_hash"], answer=self.path)
            self.assertFalse(evaluate.assess(self.case, result["observed"]))
