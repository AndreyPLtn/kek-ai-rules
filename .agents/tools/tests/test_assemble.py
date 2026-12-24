import io
import shutil
from contextlib import redirect_stdout
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / ".agents/tools/collection"))
import assemble
import catalog
import check
import recipes
import reconcile
from evaluate import snapshot


class AssemblyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_catalog_exports_match_every_package(self):
        for number, p in catalog.profiles(ROOT).items():
            with self.subTest(profile=number):
                dest = self.root / str(number)
                assemble.assemble(ROOT, number, dest, [])
                self.assertEqual(snapshot(p), snapshot(dest))

    def collection(self, copies=True):
        root = self.root / "collection"
        root.mkdir()
        sources = list(ROOT.glob("*-store"))
        if copies:
            sources.extend(catalog.profiles(ROOT).values())
        for src in sources:
            shutil.copytree(src, root / src.name, symlinks=True)
        return root

    def test_profile_copies_cannot_override_store_and_providers_are_opt_in(self):
        root = self.collection()
        for rel in [".agents/execution.md", "skills/review-change/SKILL.md", ".agents/roles/reviewer.md", ".codex/agents/reviewer.toml"]:
            (catalog.profiles(root)[3] / rel).write_text("stale")
        dest = self.root / "result"
        assemble.assemble(root, 3, dest, ["gitlab"])
        self.assertEqual((dest / ".agents/execution.md").read_bytes(),
                         (root / "rules-store/base/execution.md").read_bytes())
        self.assertEqual((dest / ".agents/roles/reviewer.md").read_bytes(),
                         (root / "roles-store/reviewer/ROLE.md").read_bytes())
        self.assertEqual((dest / "skills/review-change/SKILL.md").read_bytes(),
                         (root / "skills-store/review-change/SKILL.md").read_bytes())
        self.assertEqual(list((dest / ".agents/integrations").glob("*/*")),
                         [dest / ".agents/integrations/gitlab/INTEGRATION.md"])
        self.assertFalse((dest / ".agents/sources.toml").exists())
        self.assertFalse(list(dest.rglob("*.py")))

    def test_invalid_export_preserves_destination(self):
        for path, providers in [(self.root, []), (ROOT / "inner", []),
                                (self.root / "new", ["gitlab", "gitlab"]),
                                (self.root / "new", ["../github"])]:
            with self.assertRaises(ValueError):
                assemble.assemble(ROOT, 1, path, providers)
        self.assertFalse((self.root / "new").exists())

    def test_only_portable_skill_resources_are_exported(self):
        root = self.collection(copies=False)
        rel = Path("configure-sources/references/examples/guide.md")
        guide = root / "skills-store" / rel
        guide.parent.mkdir(parents=True, exist_ok=True)
        guide.write_text("Example.\n")
        dest = self.root / "result"
        assemble.assemble(root, 2, dest, [])
        self.assertEqual((dest / "skills" / rel).read_bytes(), guide.read_bytes())
        self.assertFalse(list((dest / "skills").glob("*/README.md")))
        self.assertFalse((dest / "skills/configure-sources/scripts").exists())

    def test_export_rejects_undeclared_skill_resources_at_source(self):
        root = self.collection(copies=False)
        cases = [(None, ".sample.ps1"), (2, "references/sample.ps1"),
                 (2, "references/.private/guide.md"), (2, "other/guide.md"),
                 (2, "references/__pycache__/guide.md")]
        for index, (number, rel) in enumerate(cases):
            dest = self.root / str(index)
            path = root / "skills-store/review-change" / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("# Example\n")
            path.chmod(0o644)
            with self.subTest(resource=rel):
                with self.assertRaises(ValueError) as error:
                    assemble.export(root, dest, number)
                self.assertIn(f"review-change/{rel}", str(error.exception))
                self.assertFalse(dest.exists())
            path.unlink()

    def test_executable_skill_update_stops_sync_before_writes(self):
        root = self.collection()
        path = root / "skills-store/configure-sources/references/discovery.md"
        path.chmod(0o755)
        before = snapshot(root)
        with self.assertRaisesRegex(ValueError, "configure-sources/references/discovery.md"):
            check.run(root, "sync")
        self.assertEqual(snapshot(root), before)

    def test_export_rejects_extra_or_duplicate_skill_fields(self):
        root = self.collection(copies=False)
        path = root / "skills-store/review-change/SKILL.md"
        original = path.read_text()
        fields = ("extra: example", "name: review-change", "description: Example", "<<: {name: review-change}")
        for index, field in enumerate(fields):
            with self.subTest(field=field):
                dest = self.root / str(index)
                path.write_text(original.replace("---\n", f"---\n{field}\n", 1))
                with self.assertRaises(ValueError) as error:
                    assemble.assemble(root, 2, dest, [])
                self.assertIn("review-change/SKILL.md", str(error.exception))
                self.assertFalse(dest.exists())

    def test_all_exports_without_existing_profiles_or_manifest(self):
        root = self.collection(copies=False)
        (root / reconcile.MANIFEST).unlink()
        dest = self.root / "all"
        assemble.export(root, dest)
        for profile in catalog.profiles(ROOT).values():
            self.assertEqual(snapshot(profile), snapshot(dest / profile.name))

    def test_lost_guides_sections_new_files_and_specialized_routes(self):
        root = self.collection()
        ps = catalog.profiles(root)
        guide = ps[6] / "dev_doc/frontend.md"
        guide.unlink()
        (ps[6] / "Makefile").write_text("")
        (ps[6] / ".agents/front-extra.md").write_text("unregistered")
        local = ps[6] / ".agents/integrations/local/INTEGRATION.md"
        local.parent.mkdir(parents=True)
        local.write_text("local")
        (ps[1] / ".agents/workflow.md").write_text("")
        (ps[2] / ".agents/verification.md").write_text("different")
        evals = ps[6] / "dev_doc/evals.md"
        evals.write_text(evals.read_text().split("## Полное и повторное ревью")[0])
        router = ps[7] / ".agents/README.md"
        router.write_text(router.read_text().replace("Verify joined behavior", "Skip this review"))
        self.assertIn("verify-integration", "\n".join(check.run(root, "check-skills")))
        for action in ("diff", "check", "sync"):
            with redirect_stdout(io.StringIO()):
                errors = "\n".join(check.run(root, action))
            for part in ("frontend.md", "workflow.md", "verification.md", "Makefile", "evals.md",
                         "front-extra.md", "local/INTEGRATION.md", "multi-repo/.agents/README.md"):
                self.assertIn(part, errors)
        self.assertFalse(guide.exists())
        self.assertEqual(local.read_text(), "local")

    def test_source_update_conflict_then_idempotent_sync(self):
        root = self.collection()
        ps = catalog.profiles(root)
        guide = root / "rules-store/base/execution.md"
        original = guide.read_text()
        guide.write_text(original + "\nNew policy.\n")
        local = ps[7] / ".agents/execution.md"
        local.write_text(original + "Local policy.\n")
        manifest = root / reconcile.MANIFEST
        before = manifest.read_bytes()
        self.assertTrue(check.run(root, "sync"))
        self.assertEqual((ps[1] / ".agents/execution.md").read_text(), original)
        self.assertEqual(manifest.read_bytes(), before)
        self.assertTrue(local.read_text().endswith("Local policy.\n"))
        local.write_text(original)
        with redirect_stdout(io.StringIO()):
            self.assertFalse(check.run(root, "sync"))
            stamp = manifest.stat().st_mtime_ns
            self.assertFalse(check.run(root, "sync"))
            self.assertEqual(stamp, manifest.stat().st_mtime_ns)
        for p in ps.values():
            self.assertEqual((p / ".agents/execution.md").read_text(), guide.read_text())

    def test_readme_columns_follow_recipe_without_overwriting_descriptions(self):
        root = self.collection()
        path = root / "profiles-store/general/profile.toml"
        path.write_text(path.read_text().replace('"maintain-docs",', '"maintain-docs", "verify-integration",'))
        index = root / "skills-store/README.md"
        index.write_text(index.read_text().replace("Проверить сквозной", "Проверить общий"))
        with redirect_stdout(io.StringIO()):
            self.assertFalse(check.run(root, "sync"))
        self.assertIn("Проверить общий", index.read_text())
        self.assertIn("| 2, 5, 7 |", index.read_text())
        self.assertFalse(check.run(root, "check-skills"))
        self.assertTrue((catalog.profiles(root)[2] / ".agents/skills/verify-integration").is_symlink())

    def test_reject_unsafe_paths_missing_blocks_and_collisions(self):
        root = self.collection()
        path = root / "profiles-store/frontend/profile.toml"
        original = path.read_text()
        for value in (original.replace("frontend.md", "../AGENTS.md"),
                      original.replace('"review",', ''),
                      original.replace('"ui-design",', '"ux-review",'),
                      original + '\n[unknown]\nflag = true\n'):
            path.write_text(value)
            with self.assertRaises(ValueError):
                recipes.load(root)
        path.write_text(original.replace('rules = ["frontend.md"]', 'rules = ["frontend.md", "execution.md"]'))
        (root / "rules-store/extensions/execution.md").write_text("collision")
        with self.assertRaisesRegex(ValueError, "конфликт"):
            assemble.assemble(root, 6, self.root / "collision", [])
        self.assertFalse((self.root / "collision").exists())

    def test_missing_incoming_links_and_orphan_sources(self):
        root = self.collection()
        (root / "profiles-store/frontend/profile.toml").write_text(
            (root / "profiles-store/frontend/profile.toml").read_text().split("[fragments]")[0])
        with self.assertRaisesRegex(ValueError, "нет пути"):
            assemble.assemble(root, 6, self.root / "broken", [])
        (root / "docs-store/extensions/unused.md").write_text("unused")
        shutil.copyfile(ROOT / "profiles-store/frontend/profile.toml", root / "profiles-store/frontend/profile.toml")
        with self.assertRaisesRegex(ValueError, "unused.md"):
            assemble.export(root, self.root / "unused")

    def test_link_permissions_and_external_store_paths(self):
        root = self.collection()
        p = catalog.profiles(root)[2]
        link = p / ".agents/skills/review-change"
        link.unlink()
        link.symlink_to("../../skills/task-handoff")
        (p / "AGENTS.md").chmod(0o755)
        errors = "\n".join(check.run(root, "sync"))
        self.assertIn("review-change", errors)
        self.assertIn("AGENTS.md", errors)
        (root / "rules-store/base/unsafe").symlink_to(self.root)
        with self.assertRaises(ValueError):
            assemble.assemble(root, 1, self.root / "outside", [])

    def test_removed_section_even_when_changed_at_source(self):
        root = self.collection()
        guide = root / "docs-store/templates/setup.md"
        guide.write_text(guide.read_text().replace("## Проверка клиента", "## Настройки"))
        with self.assertRaisesRegex(ValueError, "Проверка клиента"):
            assemble.assemble(root, 2, self.root / "no-section", [])
