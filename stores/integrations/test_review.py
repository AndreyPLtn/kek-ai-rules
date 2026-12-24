"""Offline API contracts for both standalone review readers."""
import importlib.util
import io
import json
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch


def load(name):
    path = Path(__file__).resolve().parent / name / "scripts/prepare_review.py"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


github, gitlab = load("github"), load("gitlab")
HOST, PROJECT = "git.example.org", "org/service"
BASE, TARGET, TIP = "a" * 40, "b" * 40, "c" * 40
PR = dict(number=4, changed_files=1, base=dict(repo=dict(full_name=PROJECT), sha=TARGET, ref="main"),
          head=dict(repo=dict(full_name="fork/service"), sha=TIP))
MR = dict(iid=4, id=22, web_url=f"https://{HOST}/{PROJECT}/-/merge_requests/4",
          project_id=1, target_project_id=1, source_project_id=2)
FILE = dict(filename="a.py", status="modified", patch="change")
VERSION = dict(id=9, merge_request_id=22, real_size="1", state="collected",
               start_commit_sha=TARGET, base_commit_sha=BASE, head_commit_sha=TIP,
               diffs=[dict(old_path="a.py", new_path="b.py", diff="change", deleted_file=False)])


class ReviewReaders(unittest.TestCase):
    def test_pagination_and_revision(self):
        data = PR | dict(changed_files=101)
        pages = [[FILE | dict(filename=str(i)) for i in range(100)], [FILE]]
        read = Mock(side_effect=[data, *pages, data])
        result = github.prepare(HOST, PROJECT, 4, read, TIP)
        self.assertEqual(len(result["files"]), 101)
        self.assertEqual(result["gaps"], [])
        self.assertTrue(read.call_args_list[2].args[0].endswith("page=2"))
        self.assertEqual(result["comparison"], TARGET + "..." + TIP)
        self.assertEqual(result["source"], "fork/service")
        with self.assertRaises(ValueError):
            github.prepare(HOST, PROJECT, 4, Mock(side_effect=[PR, [FILE], data]))
        for wrong in [dict(number=5), dict(base=PR["base"] | dict(repo=dict(full_name="org/other")))]:
            with self.assertRaises(ValueError):
                github.prepare(HOST, PROJECT, 4, Mock(return_value=PR | wrong))

    def test_missing_patches_limits_and_duplicates(self):
        data = PR | dict(changed_files=3001)
        read = Mock(side_effect=[data, [FILE | dict(patch=None, status="renamed")], data])
        result = github.prepare(HOST, PROJECT, 4, read)
        self.assertEqual(result["gaps"], ["file_count", "file_limit", "missing_old_path", "missing_patch"])
        with self.assertRaises(ValueError):
            github.prepare(HOST, PROJECT, 4, Mock(side_effect=[PR, [FILE, FILE]]))

    def test_mr_version_identity_and_limits(self):
        read = Mock(side_effect=[MR, VERSION])
        result = gitlab.prepare(HOST, PROJECT, 4, 9, read, TIP)
        self.assertEqual(result["comparison"], BASE + ".." + TIP)
        self.assertEqual(result["target"], TARGET)
        self.assertEqual(result["gaps"], [])
        self.assertEqual(read.call_args.args[0], "projects/org%2Fservice/merge_requests/4/versions/9")
        for wrong in [dict(id=10), dict(merge_request_id=23), dict(head_commit_sha=BASE)]:
            with self.assertRaises(ValueError):
                gitlab.prepare(HOST, PROJECT, 4, 9, Mock(side_effect=[MR, VERSION | wrong]), TIP)
        with self.assertRaises(ValueError):
            gitlab.prepare(HOST, "org/other", 4, 9, Mock(return_value=MR))
        files = [VERSION["diffs"][0] | dict(collapsed=True, diff=""),
                 dict(old_path="old", new_path="old", deleted_file=True, too_large=True)]
        partial = VERSION | dict(real_size="1000+", state="overflow", diffs=files)
        result = gitlab.prepare(HOST, PROJECT, 4, 9, Mock(side_effect=[MR, partial]))
        self.assertEqual(result["gaps"], ["collapsed", "file_count", "missing_patch", "too_large",
                                          "version_incomplete"])

    def test_get_only_and_no_content_in_output(self):
        for reader, cmd, args, data in [(github, "gh", [], [PR, [FILE], PR]),
                                        (gitlab, "glab", ["--version", "9"], [MR, VERSION])]:
            params = ["prepare", "--host", HOST, "--project", PROJECT, "--number", "4", *args]
            out = io.StringIO()
            calls = [Mock(stdout=json.dumps(item).encode()) for item in data]
            with patch.object(sys, "argv", params), redirect_stdout(out), patch.object(
                    subprocess, "run", side_effect=calls) as run:
                self.assertEqual(reader.main(), 0)
                for call in run.call_args_list:
                    self.assertEqual(call.args[0][:-1], [cmd, "api", "--hostname", HOST, "--method", "GET"])
            self.assertNotIn('"change"', out.getvalue())
            self.assertEqual(json.loads(out.getvalue())["head"], TIP)
            with patch.object(sys, "argv", params), patch.object(subprocess, "run", side_effect=OSError("secret")):
                with self.assertRaises(SystemExit) as exc:
                    reader.main()
                self.assertNotIn("secret", str(exc.exception))


if __name__ == "__main__":
    unittest.main()
