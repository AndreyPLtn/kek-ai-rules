import io
import json
import os
import sqlite3
import sys
import subprocess
import tempfile
import unittest
from contextlib import closing, redirect_stdout, redirect_stderr
from pathlib import Path
from unittest.mock import Mock, patch

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
import gitlab
import reviews


class InboxTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="gitlab fixture ")
        self.addCleanup(temp.cleanup)
        home = self.home = Path(temp.name)
        self.enterContext(patch.dict(os.environ, {
            "PATH": os.environ["PATH"], "HOME": str(home), "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_ALLOW_PROTOCOL": "file", "GIT_AUTHOR_NAME": "Test", "GIT_COMMITTER_NAME": "Test",
            "GIT_AUTHOR_EMAIL": "me@example.org", "GIT_COMMITTER_EMAIL": "me@example.org",
        }, clear=True))
        self.addCleanup(os.umask, os.umask(0o077))
        self.root = home / "my workspace"
        self.repo = self.root / "web"
        self.repo.mkdir(parents=True)
        self.host = "gitlab.example.org"
        self.git("init", "-q", "-b", "trunk")
        self.git("remote", "add", "origin", f"git@{self.host}:example/web.git")
        (self.repo / "file").write_text("baseline")
        self.git("add", "file")
        self.git("commit", "-qm", "TEAM-42")
        self.sha = self.git("rev-parse", "HEAD")
        (self.repo / "file").write_text("draft")
        self.note = dict(id=19, system=False, author=dict(id=2, username="reviewer"),
                         body="check this", updated_at="ts", resolvable=True)
        self.items = {}
        self.api = Mock(base=f"https://{self.host}")
        self.api.get.return_value = (dict(id=1, email="me@example.org"), None)
        self.paths = {
            "merge_requests": [dict(iid=1, project_id=9, author=dict(id=1), title="TEAM-42",
                                    source_branch="work", sha=self.sha,
                                    web_url=f"{self.api.base}/example/web/-/merge_requests/1")],
            "projects/9/merge_requests/1/discussions": [dict(id="thread", notes=[self.note])],
        }
        self.api.pages.side_effect = lambda path, **kwargs: self.paths.get(path, [])

    def git(self, *args):
        return gitlab.git(self.repo, *args)

    def cli(self, *args):
        argv = ["reviews", "--root", str(self.root), "--host", self.host, *args]
        with patch.object(sys, "argv", argv), patch.object(gitlab, "GitLab", return_value=self.api), \
                patch.dict(os.environ, GITLAB_TOKEN="dummy"), redirect_stdout(io.StringIO()) as out, \
                redirect_stderr(io.StringIO()):
            reviews.main()
            return out.getvalue().strip()

    def thread(self):
        return json.loads(self.cli("show", "--issue", "TEAM-42"))["items"][0]["threads"][0]

    def test_revision_and_feedback_invalidate_verification(self):
        self.cli("sync")
        version = self.thread()["version"]
        self.cli("mark", version, "verified", "local-report")
        self.assertEqual(self.thread()["state"], "verified")
        self.paths["merge_requests"][0]["sha"] = "b" * 40
        self.cli("sync")
        self.assertEqual(self.thread()["state"], "received")
        with self.assertRaises(ValueError):
            self.cli("mark", version, "verified", "stale")
        latest = self.thread()["version"]
        self.note["body"] = "updated"
        self.cli("sync")
        self.assertNotEqual(self.thread()["version"], latest)

    def test_failure_retains_offline_snapshot(self):
        self.cli("sync")
        before = self.thread()
        self.api.get.side_effect = ValueError("offline")
        with self.assertRaises(ValueError):
            self.cli("sync")
        self.assertEqual(self.thread(), before)
        with self.assertRaises(ValueError):
            self.cli("show", "--issue", "TEAM-4")

    def test_discussion_has_its_own_revision_and_diff_sides(self):
        self.note["position"] = dict(base_sha="1"*40, start_sha="2"*40, head_sha="3"*40,
                                     old_path="before", new_path="after", old_line=19)
        self.cli("sync")
        job = Path(self.cli("prepare", "--ref", "web!1"))
        item = json.loads((job / "feedback.json").read_text())["items"][0]
        comment = item["threads"][0]
        self.assertEqual(item["sha"], self.sha)
        self.assertEqual(comment["reviewed_sha"], "3"*40)
        self.assertEqual((comment["file"], comment["line"]), ("before", 19))
        self.assertEqual(comment["position"]["new_path"], "after")
        self.cli("mark", comment["version"], "verified", "report")
        self.note["position"]["head_sha"] = "4"*40
        self.cli("sync")
        self.assertEqual(self.thread()["state"], "received")
        self.assertNotEqual(self.thread()["version"], comment["version"])
        self.note["position"]["head_sha"] = "invalid"
        with self.assertRaises(ValueError):
            self.cli("sync")
        self.assertEqual(self.thread()["reviewed_sha"], "4"*40)

    def test_coverage_survives_sync_and_resets_on_success(self):
        self.git("update-ref", "refs/remotes/origin/trunk", "HEAD")
        def partial(path, **kwargs):
            if "/repository/commits/" in path:
                raise gitlab.NotFound()
            return self.paths.get(path, [])
        self.api.pages.side_effect = partial
        self.cli("sync")
        report = json.loads(self.cli("show"))
        self.assertEqual(report["gaps"], [dict(project="example/web", sha=self.sha, http_status=404)])
        self.assertIsNone(self.thread()["reviewed_sha"])
        job = Path(self.cli("prepare", "--ref", "web!1"))
        self.assertEqual(json.loads((job / "feedback.json").read_text())["snapshot_gap_count"], 1)
        self.api.pages.side_effect = lambda path, **kw: self.paths.get(path, [])
        self.cli("sync")
        self.assertEqual(json.loads(self.cli("show"))["gaps"], [])

    def test_enrichment_preserves_pending_dispatch(self):
        self.cli("sync")
        version = self.thread()["version"]
        self.cli("mark", version, "dispatched", "previous-job")
        self.note["commit_id"] = "1" * 40
        self.cli("sync")
        self.assertEqual(self.thread()["previous_dispatch"], version)
        with self.assertRaises(ValueError):
            self.cli("prepare", "--ref", "web!1")
        self.assertTrue(Path(self.cli("prepare", "--ref", "web!1", "--repeat")).is_dir())

    def test_dispatch_survives_enrichment_of_an_existing_position(self):
        self.note["position"] = dict(head_sha="2"*40, new_path="file", new_line=9)
        self.cli("sync")
        original = self.thread()
        self.cli("mark", original["version"], "dispatched", "previous-job")
        self.note["commit_id"] = "3"*40
        self.cli("sync")
        self.cli("sync")
        current = self.thread()
        self.assertEqual(current["reviewed_sha"], original["reviewed_sha"])
        self.assertNotEqual(current["version"], original["version"])
        self.assertEqual(current.get("previous_dispatch"), original["version"])
        with patch.object(reviews, "dispatch") as runner:
            with self.assertRaises(ValueError):
                self.cli("dispatch", "--ref", "web!1", "--", "runner")
            runner.assert_not_called()
        self.cli("mark", current["version"], "assessed", "previous job checked")
        self.cli("sync")
        self.assertNotIn("previous_dispatch", self.thread())
        self.assertTrue(Path(self.cli("prepare", "--ref", "web!1")).is_dir())

    def test_reply_union_and_conflicting_edits(self):
        sha = "3"*40
        self.paths["projects/9/merge_requests/1/commits"] = [dict(id=sha, author_email="me@example.org")]
        endpoint = f"projects/example%2Fweb/repository/commits/{sha}/discussions"
        mr = self.paths["projects/9/merge_requests/1/discussions"][0]["notes"]
        mr.append(dict(self.note, id=20))
        self.note["updated_at"] = "2026-01-01T10:00:00Z"
        newer = dict(self.note, body="edited", updated_at="2026-01-01T11:00:01+01:00")
        self.paths[endpoint] = [dict(id="commit", notes=[newer, dict(self.note, id=21)])]
        self.cli("sync")
        thread = self.thread()
        self.assertEqual([n["id"] for n in thread["notes"]], [19, 20, 21])
        self.assertEqual(thread["notes"][0]["body"], "edited")
        newer["updated_at"] = self.note["updated_at"]
        with self.assertRaisesRegex(ValueError, "19"):
            self.cli("sync")
        self.assertEqual(self.thread(), thread)

    def test_pre_upgrade_position_pending_after_missing_snapshot(self):
        self.note["position"] = dict(head_sha="1"*40, new_path="file", new_line=9)
        self.cli("sync")
        previous = self.thread()["version"]
        path = reviews.inbox_path(self.root, self.host, self.home / ".local/state/agent-reviews")
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("DROP TABLE pending_dispatch")
            db.execute("INSERT INTO receipts VALUES (?,?,?)", (previous, "dispatched", "old"))
        self.assertEqual(self.thread()["state"], "dispatched")
        changes = self.paths.pop("merge_requests")
        self.cli("sync")
        self.paths["merge_requests"] = changes
        self.note["commit_id"] = "2"*40
        self.cli("sync")
        self.assertEqual(self.thread()["previous_dispatch"], previous)
        self.paths["merge_requests"][0]["sha"] = "3"*40
        self.cli("sync")
        self.assertNotIn("previous_dispatch", self.thread())

    def test_duplicate_commit_view_retains_position_and_replies(self):
        sha = "3" * 40
        self.paths["projects/9/merge_requests/1/commits"] = [dict(id=sha, author_email="me@example.org")]
        endpoint = f"projects/example%2Fweb/repository/commits/{sha}/discussions"
        self.paths[endpoint] = [dict(id="commit", notes=[self.note.copy(), dict(self.note, id=22)])]
        self.note["position"] = dict(head_sha="2" * 40, new_path="file", new_line=9)
        self.cli("sync")
        thread = self.thread()
        self.assertEqual(thread["reviewed_sha"], "2" * 40)
        self.assertEqual(thread["position"]["commit_id"], sha)
        self.assertEqual((thread["line"], len(thread["notes"])), (9, 2))

    def test_pending_legacy_commit_view_survives_merge_with_mr(self):
        sha = "3" * 40
        self.paths["projects/9/merge_requests/1/commits"] = [dict(id=sha, author_email="me@example.org")]
        endpoint = f"projects/example%2Fweb/repository/commits/{sha}/discussions"
        self.paths[endpoint] = [dict(id="commit", notes=[self.note.copy(), dict(self.note, id=22)])]
        self.note["position"] = dict(head_sha="2" * 40, new_path="file", new_line=9)
        changes = self.paths.pop("merge_requests")
        self.cli("sync")
        self.paths["merge_requests"] = changes
        # Before position tracking, the view with more replies supplied the whole thread.
        legacy = dict(id="commit", url=f"{self.api.base}/example/web/-/commit/{sha}#note_19",
                      file="", line=None, notes=[dict(id=n, author="reviewer", body="check this",
                                                       updated="ts") for n in (19, 22)])
        item = dict(project="example/web", ref="web!1", sha=self.sha)
        version = reviews.key(item, legacy)
        path = reviews.inbox_path(self.root, self.host, self.home / ".local/state/agent-reviews")
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("INSERT INTO receipts VALUES (?,?,?)", (version, "dispatched", "previous-job"))
        self.cli("sync")
        thread = self.thread()
        self.assertEqual(thread["id"], "thread")
        self.assertNotIn("_legacy_location", thread)
        self.assertNotIn("_legacy_version", thread)
        self.assertEqual(thread["previous_dispatch"], version)
        # A recovered legacy receipt still protects the operation as new replies arrive.
        self.paths[endpoint][0]["notes"].append(dict(self.note, id=23))
        self.cli("sync")
        thread = self.thread()
        self.assertEqual(thread.get("previous_dispatch"), version)
        with self.assertRaises(ValueError):
            self.cli("prepare", "--ref", "web!1")
        with patch.object(reviews, "dispatch") as runner:
            with self.assertRaises(ValueError):
                self.cli("dispatch", "--ref", "web!1", "--", "runner")
            runner.assert_not_called()
        self.cli("mark", thread["version"], "assessed", "previous job checked")
        self.cli("sync")
        self.assertNotIn("previous_dispatch", self.thread())
        self.assertTrue(Path(self.cli("prepare", "--ref", "web!1")).is_dir())

    def test_receipt_history_including_legacy_snapshot(self):
        self.cli("sync")
        version = self.thread()["version"]
        path = reviews.inbox_path(self.root, self.host, self.home / ".local/state/agent-reviews")
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("CREATE TABLE legacy AS SELECT owner, updated, items FROM snapshot")
            db.execute("DROP TABLE snapshot")
            db.execute("ALTER TABLE legacy RENAME TO snapshot")
            db.execute("INSERT INTO receipts VALUES (?,?,?)", (version, "verified", "original"))
        self.assertIsNone(json.loads(self.cli("show"))["gaps"])
        self.assertEqual(json.loads(self.cli("history", version))[0]["evidence"], "original")
        self.cli("mark", version, "published", "link")
        self.cli("mark", version, "resolved", "resolution")
        self.assertEqual(self.thread()["state"], "resolved")
        self.note["body"] = "changed"
        self.cli("sync")
        events = json.loads(self.cli("history", version))
        self.assertEqual([e["evidence"] for e in events], ["original", "link", "resolution"])
        self.assertIsNone(events[0]["recorded"])
        self.assertTrue(events[-1]["recorded"])
        self.assertEqual(self.thread()["state"], "received")

    def test_worktree_and_explicit_dispatch(self):
        self.cli("sync")
        job = Path(self.cli("prepare", "--ref", "web!1"))
        self.assertEqual(self.thread()["state"], "received")
        self.assertEqual(gitlab.git(job / "repo-1", "rev-parse", "HEAD"), self.sha)
        runner = self.home / "runner.py"
        runner.write_text('''import json, os, sys
from pathlib import Path
assert "GITLAB_TOKEN" not in os.environ
item = json.load(sys.stdin)["items"][0]
(Path(item["checkout"]) / "file").write_text("fix")
print("draft reply")
''')
        args = ("dispatch", "--ref", "web!1", "--", sys.executable, "-IB", str(runner))
        job = Path(self.cli(*args))
        self.assertEqual((job / "repo-1/file").read_text(), "fix")
        self.assertEqual((job / "result.md").read_text().strip(), "draft reply")
        self.assertEqual((self.repo / "file").read_text(), "draft")
        self.assertEqual(self.thread()["state"], "dispatched")
        with self.assertRaises(ValueError):
            self.cli(*args)

    def test_failed_runner_requires_reconciliation(self):
        self.cli("sync")
        with self.assertRaises(ValueError):
            self.cli("dispatch", "--ref", "web!1", "--", sys.executable, "-c", "exit(2)")
        self.assertEqual(self.thread()["state"], "dispatched")
        with self.assertRaises(ValueError):
            self.cli("prepare", "--ref", "web!1")
        job = Path(self.cli("prepare", "--ref", "web!1", "--repeat"))
        self.assertTrue((job / "feedback.json").exists())

    def test_commit_and_ignored_threads(self):
        self.paths["merge_requests"] = []
        self.git("update-ref", "refs/remotes/origin/trunk", "HEAD")
        endpoint = f"projects/example%2Fweb/repository/commits/{self.sha}/discussions"
        self.paths[endpoint] = [dict(id="one", notes=[self.note]), dict(id="two", notes=[dict(self.note, resolved=True)])]
        self.cli("sync")
        report = json.loads(self.cli("show", "--ref", "web@" + self.sha[:12]))
        self.assertEqual(len(report["items"][0]["threads"]), 1)
        self.assertEqual(report["items"][0]["threads"][0]["reviewed_sha"], self.sha)

    def test_scope_and_pagination(self):
        (self.root / "alias").symlink_to(self.repo)
        self.assertEqual(set(json.loads(self.cli("status"))), {"web"})
        with self.assertRaises(ValueError):
            gitlab.projects(self.root, self.host + ".invalid")
        with self.assertRaises(ValueError):
            gitlab.GitLab("bad/name", "test")
        api = gitlab.GitLab(self.host, "test")
        with patch.object(api, "get", side_effect=[([{"id": 1}], "2"), ([{"id": 2}], "")]):
            self.assertEqual(len(list(api.pages("test"))), 2)
        self.assertIsNone(gitlab.DirectOnly().redirect_request())

    def test_tracker_independent_search_and_explicit_scope(self):
        mr = self.paths["merge_requests"][0]
        mr["title"] = "Fix X-42, #42, other/web#98 and support:987"
        mr["source_branch"] = "feature/TEAM-42"
        self.cli("sync")
        for key in ("X-42", "#42", "example/web#42", "other/web#98", "support:987", "team-42"):
            report = json.loads(self.cli("show", "--issue", key))
            self.assertEqual(report["selection"], "candidates")
        for key in ("X-4", "other/web#42", "web#98", "#98", ".*"):
            with self.assertRaises(ValueError):
                self.cli("show", "--issue", key)
        for action in ("prepare", "dispatch"):
            with self.assertRaisesRegex(ValueError, "кандидатов"):
                self.cli(action, "--issue", "X-42", *(["--", "unused"] if action == "dispatch" else []))
        self.assertEqual(self.thread()["state"], "received")

    def test_explicit_links_ignore_text_and_require_complete_scope(self):
        self.cli("sync")
        path = self.home / "links.toml"
        args = ["--issue", "ops:case/17", "--links", str(path)]
        def links(host, targets):
            path.write_text(f'host="{host}"\n[issues]\n"ops:case/17" = {json.dumps(targets)}\n')
        links(self.host, ["example/web!1"])
        self.assertEqual(json.loads(self.cli("show", *args))["selection"], "mapped")
        job = Path(self.cli("prepare", *args))
        self.assertEqual(gitlab.git(job / "repo-1", "rev-parse", "HEAD"), self.sha)
        for host, keys in [(self.host, ["example/web!1", "other/web!1"]),
                           ("elsewhere.invalid", ["example/web!1"]), (self.host, [])]:
            links(host, keys)
            with self.assertRaises(ValueError):
                self.cli("prepare", *args)

    def test_snapshot_reader_checks_identity_and_hides_content(self):
        self.cli("sync")
        os.environ.update(REVIEW_HOST=self.host, REVIEW_ROOT=str(self.root))
        request = dict(source="feedback", resource="example/web!1", kind="review", via="cli:reviews",
                       container="example/web", provider="gitlab", operation="read")
        reader = TOOLS / "probe.py"
        for changes, status in [({}, "available"), ({"container": "example/elsewhere"}, "partial"),
                                ({"resource": "example/web!2"}, "partial"), ({"operation": "write"}, "unsupported")]:
            req = request | changes
            result = subprocess.run([reader], input=json.dumps(req), capture_output=True, text=True, check=True)
            self.assertEqual(json.loads(result.stdout), {"source": "feedback", "resource": req["resource"],
                                                        "status": status})
            self.assertEqual(result.stderr, "")
        self.assertEqual(self.thread()["state"], "received")
