"""Offline tests. Run with python3 -IB test_sources.py."""
from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sources

LOCAL = """[sources.docs]
kind = "document"
area = "pay"
provider = "markdown"
via = "local"
path = "../specs"
authority = ["approved_requirements"]
operations = ["read"]
"""
REMOTE = """[sources.tasks]
kind = "issue"
area = "pay"
provider = "tracker"
via = "mcp:team"
container = "PAY"
authority = ["task_scope"]
operations = ["read", "comments"]
"""


class SourceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="project sources ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.file = self.root / ".agents/sources.toml"
        self.file.parent.mkdir()
        (self.root / "specs").mkdir()
        (self.root / "specs/report.md").write_text("private sample")

    def load(self, config):
        self.file.write_text(config)
        return sources.load(self.file)

    def cli(self, *args):
        return subprocess.run([sys.executable, "-IB", sources.__file__, *args],
                              cwd=self.root, env={"PATH": os.environ["PATH"]},
                              text=True, capture_output=True)

    def test_absence_and_bad_configuration(self):
        self.assertEqual(json.loads(self.cli("check").stdout)["registry"], "absent")
        self.assertNotEqual(self.cli("check", "--config", "missing.toml").returncode, 0)
        self.assertNotEqual(self.cli("probe", "--source", "docs", "--resource", ".").returncode, 0)
        for extra in ['token="redacted"', 'command="redacted"', 'operations=["publish"]',
                      'related_source="docs"', 'password = [', 'authority = 1']:
            self.file.write_text(LOCAL + extra)
            result = self.cli("check")
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn("redacted", result.stderr + result.stdout)

    def test_syntax_and_scopes(self):
        for config in (LOCAL.replace("../specs", "../../elsewhere"), LOCAL.replace("../specs", "/"),
                       REMOTE.replace("PAY", "https://example.invalid"), REMOTE.replace("mcp:team", "cli:sh -c"),
                       REMOTE.replace("comments", "threads"), REMOTE.replace("task_scope", "task scope"),
                       LOCAL + REMOTE.replace("task_scope", "approved_requirements")):
            with self.subTest(config=config), self.assertRaises(ValueError):
                self.load(config)

    def test_provider_changes_preserve_intent(self):
        for config in [REMOTE, REMOTE.replace("mcp:team", "cli:forge").replace("tracker", "forge"),
                       REMOTE.replace("mcp:team", "local").replace('container = "PAY"', 'path = "../specs"')]:
            name, _ = sources.choose(self.load(config), kind="issue", authority="task_scope",
                                     area="pay", operation="read")
            self.assertEqual(name, "tasks")

    def test_overlapping_keys_require_evidence(self):
        items = self.load(REMOTE + REMOTE.replace("tasks", "ops").replace('"pay"', '"ops"'))
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            sources.choose(items, kind="issue")
        with self.assertRaisesRegex(ValueError, "unmapped"):
            sources.choose(items, "tasks", area="ops")
        self.assertEqual(sources.choose(items, area="ops")[0], "ops")
        with self.assertRaisesRegex(ValueError, "unsupported"):
            sources.choose(items, "tasks", operation="history")
        self.assertEqual(sources.choose(items, "tasks", operation="read")[0], "tasks")

    def test_unknown_operations_are_distinct_from_empty_and_verified(self):
        unknown = LOCAL.replace('operations = ["read"]', '')
        self.load(unknown)
        select = ("select", "--source", "docs")
        probe = ("probe", "--source", "docs", "--resource", "report.md")
        self.assertEqual(self.cli(*select).returncode, 0)
        for operation, status in (("read", "unknown"), ("history", "unknown"), ("threads", "unsupported")):
            result = self.cli(*select, "--operation", operation)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(status, result.stderr)
        self.assertEqual(json.loads(self.cli(*probe).stdout)["status"], "available")
        self.assertEqual(self.file.read_text(), unknown)
        self.load(unknown + "operations = []\n")
        for args in ((*select, "--operation", "read"), probe):
            result = self.cli(*args)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("unsupported", result.stderr)

    def test_portable_validation_examples(self):
        examples = Path(__file__).resolve().parents[1] / "references/validation-cases.md"
        registry = examples.read_text(encoding="utf-8").split("```toml\n", 1)[1].split("```", 1)[0]
        entries = self.load(registry)
        self.assertEqual(sources.choose(entries, kind="issue", area="payments", operation="read")[0], "pay")
        for expected, params in [
            ("ambiguous", dict(kind="issue", operation="read")),
            ("unmapped", dict(alias="pay", area="operations")),
            ("unsupported", dict(alias="pay", operation="history")),
            ("unknown", dict(alias="ops", operation="read")),
        ]:
            with self.subTest(params=params), self.assertRaisesRegex(ValueError, expected):
                sources.choose(entries, **params)
        for invalid in [registry.replace('"operations"', '"payments"'),
                        registry.replace('["read"]', '["read", "read"]'),
                        registry.replace('["read"]', '["read", "threads"]'),
                        registry.replace('[sources.pay]', '[sources.pay]\nrelated_source = "ops"')]:
            with self.subTest(registry=invalid), self.assertRaises(ValueError):
                self.load(invalid)
        local = registry.replace('via = "mcp:team"\ncontainer = "PAY"', 'via = "local"\npath = "../docs"')
        (self.root / "docs").mkdir()
        self.assertEqual(self.load(local)["pay"]["path"], "../docs")
        (self.root / "docs").rmdir()
        (self.root / "docs").symlink_to(self.root.parent)
        with self.assertRaisesRegex(ValueError, "за пределами проекта"):
            self.load(local)

    def test_review_requires_known_code_when_linked(self):
        review = REMOTE.replace("tasks", "feedback").replace("issue", "review").replace(
            "comments", "threads") + 'related_source="repo"\n'
        with self.assertRaises(ValueError):
            self.load(review)
        self.load(review + LOCAL.replace("docs", "repo").replace("document", "code"))

    def test_check_doctor_and_select_do_not_probe(self):
        self.load(REMOTE)
        for args in (["check"], ["doctor"], ["select", "--kind", "issue"], ["list"]):
            with patch.object(sys, "argv", ["sources", *args, "--config", str(self.file)]), \
                    patch.dict(os.environ, {}, clear=True), redirect_stdout(io.StringIO()), \
                    patch.object(sources, "probe", side_effect=AssertionError):
                self.assertEqual(sources.main(), 0)
        self.assertIn("check_in_client", self.cli("doctor").stdout)
        self.assertIn("unsupported", self.cli("probe", "--source", "tasks", "--resource", "PAY-1").stdout)

    def test_probe_honors_scope_and_checks_read_only(self):
        self.load(LOCAL)
        args = ["probe", "--source", "docs", "--resource", "report.md"]
        for flag, value in (("--area", "ops"), ("--kind", "issue"), ("--authority", "task_scope"),
                            ("--operation", "history")):
            with self.subTest(flag=flag):
                result = self.cli(*args, flag, value)
                self.assertNotEqual(result.returncode, 0)
                self.assertNotIn('"available"', result.stdout)
        result = self.cli(*args, "--area", "pay", "--kind", "document", "--operation", "read")
        self.assertEqual(result.returncode, 0)

    def test_local_sample_limits_and_missing(self):
        self.load(LOCAL)
        (self.root / "specs/alias").symlink_to(self.file)
        def run(sample):
            return self.cli("probe", "--source", "docs", "--resource", sample)
        for value in ("alias", "../.agents/sources.toml", "unknown", "/etc", "."):
            self.assertNotEqual(run(value).returncode, 0)
        result = run("report.md")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout), {"source": "docs", "status": "available"})

    def test_reader_scope_outcome_and_no_raw_output(self):
        self.load(REMOTE)
        runner = self.root / "test reader"
        args = ["probe", "--source", "tasks", "--resource", "PAY-1", "--reader", str(runner)]
        for alias, status, code in [("tasks", "available", 0), ("other", "available", 1),
                                     ("tasks", "partial", 1), ("tasks", "unauthorized", 1)]:
            runner.write_text(f"""#!{sys.executable}
import json, sys
q = json.load(sys.stdin)
assert (q['operation'], q['container'], q['resource']) == ('read', 'PAY', 'PAY-1')
print(json.dumps(dict(source='{alias}', resource=q['resource'], status='{status}', text='private')))
""")
            runner.chmod(0o700)
            r = self.cli(*args)
            self.assertEqual(r.returncode, code)
            self.assertEqual(json.loads(r.stdout)["status"], status if alias == "tasks" else "unavailable")
            self.assertNotIn("private", r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
