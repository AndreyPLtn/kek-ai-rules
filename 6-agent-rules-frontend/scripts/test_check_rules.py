#!/usr/bin/env python3
"""Exercise bundle validation on isolated relocated and deliberately damaged copies."""

import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


BUNDLE = Path(__file__).resolve().parent.parent


def snapshot(root):
    result = {}
    for base, dirs, files in os.walk(root, followlinks=False):
        for name in dirs + files:
            path = Path(base) / name
            if path.is_symlink():
                result[str(path.relative_to(root))] = ("link", os.readlink(path))
            elif path.is_file():
                result[str(path.relative_to(root))] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


class BundleChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="front-rules-check-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "receiving project"
        shutil.copytree(BUNDLE, self.root, symlinks=True, ignore=shutil.ignore_patterns("__pycache__"))

    def run_check(self):
        return subprocess.run(
            [sys.executable, "-B", str(self.root / "scripts/check_rules.py")],
            cwd=self.temp.name, capture_output=True, text=True, check=False,
        )

    def assert_rejected(self):
        result = self.run_check()
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("Traceback", result.stderr)

    def test_relocated_bundle_is_valid_and_checker_is_read_only(self):
        before = snapshot(self.root)
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(before, snapshot(self.root))

    def test_missing_discovery_alias_is_rejected(self):
        (self.root / ".agents/skills/ui-design").unlink()
        self.assert_rejected()

    def test_broken_symlink_is_rejected(self):
        alias = self.root / ".claude/skills/ui-design"
        alias.unlink()
        alias.symlink_to("../../skills/does-not-exist")
        self.assert_rejected()

    def test_directory_link_cycle_is_rejected(self):
        (self.root / ".agents/loop").symlink_to(".")
        self.assert_rejected()

    def test_link_outside_root_is_rejected(self):
        with (self.root / "AGENTS.md").open("a") as stream:
            stream.write("\n[escaped](../outside.md)\n")
        self.assert_rejected()

    def test_missing_markdown_target_is_rejected(self):
        with (self.root / "AGENTS.md").open("a") as stream:
            stream.write("\n[missing](missing.md)\n")
        self.assert_rejected()

    def test_canonical_only_relative_link_is_rejected_at_alias(self):
        with (self.root / "skills/research-code/SKILL.md").open("a") as stream:
            stream.write("\n[canonical-only](../../AGENTS.md)\n")
        result = self.run_check()
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn(".agents/skills/research-code/SKILL.md", result.stderr)
        self.assertIn(".claude/skills/research-code/SKILL.md", result.stderr)

    def test_wrong_role_route_is_rejected(self):
        path = self.root / ".codex/agents/ui-designer.toml"
        path.write_text(path.read_text().replace("roles/ui-designer.md", "roles/developer.md"))
        self.assert_rejected()

    def test_invalid_toml_is_rejected(self):
        (self.root / ".codex/config.toml").write_text("[agents\n")
        self.assert_rejected()

    def test_wrong_adapter_field_type_is_rejected_without_crashing(self):
        path = self.root / ".codex/agents/ui-designer.toml"
        path.write_text('name = "ui-designer"\ndescription = "Designer"\ndeveloper_instructions = 42\n')
        self.assert_rejected()

    def test_skill_name_mismatch_is_rejected(self):
        path = self.root / "skills/research-code/SKILL.md"
        path.write_text(path.read_text().replace("name: research-code", "name: another-skill", 1))
        self.assert_rejected()

    def test_materialized_fallback_copies_work_and_detect_drift(self):
        for client in (".agents", ".claude"):
            for alias in (self.root / client / "skills").iterdir():
                source = alias.resolve()
                alias.unlink()
                shutil.copytree(source, alias)
        for alias in (self.root / ".claude/agents").iterdir():
            data = alias.read_bytes()
            alias.unlink()
            alias.write_bytes(data)
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stderr)
        with (self.root / ".claude/skills/ui-design/SKILL.md").open("a") as stream:
            stream.write("\nClient-only drift.\n")
        self.assert_rejected()


if __name__ == "__main__":
    unittest.main()
