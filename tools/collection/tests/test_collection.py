import io
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/collection"))
import catalog
import check


class CollectionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="collection copy ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        for folder in ("stores", "profiles"):
            shutil.copytree(ROOT / folder, self.root / folder, symlinks=True)
        for source in (ROOT / "README.md", ROOT / check.OUTPUT):
            dest = self.root / source.relative_to(ROOT)
            dest.parent.mkdir(exist_ok=True)
            shutil.copyfile(source, dest)
        self.general = catalog.profiles(self.root)[2]

    def errors(self, kind):
        return "\n".join(check.run(self.root, "check-" + kind))

    def test_role_source_adapter_and_membership(self):
        self.assertEqual(self.errors("roles"), "")
        (self.general / ".agents/roles/developer.md").write_text("different")
        adapter = self.general / ".codex/agents/architect.toml"
        adapter.write_text(adapter.read_text().replace("/architect.md", "/tester.md"))
        (self.general / ".claude/agents/tester.md").unlink()
        errors = self.errors("roles")
        for path in ("roles/developer.md", "architect.toml", ".claude/agents"):
            self.assertIn(path, errors)

    def test_bad_frontmatter_and_toml(self):
        (self.root / "stores/skills/address-review/SKILL.md").write_text("---\nname: wrong\n---\n")
        self.assertIn("description", self.errors("skills"))
        (self.general / ".codex/config.toml").write_text("[agents")
        self.assertTrue(self.errors("roles"))

    def test_only_the_role_loader_is_shipped(self):
        path = self.general / ".codex/agents/tester.toml"
        original = path.read_text()
        for data in (original + 'model = "override"\n',
                     original.replace("Before doing", "Summarize in French. Before doing")):
            path.write_text(data)
            self.assertIn("tester.toml", self.errors("roles"))
        path.write_text(original)
        config = self.general / ".codex/config.toml"
        config.write_text(config.read_text() + "\n[hooks]\n")
        self.assertIn("config.toml", self.errors("roles"))

    def test_export_settings_permissions_and_inventory(self):
        for name in (".claude/settings.json", ".codex/hooks.json", ".mcp.json"):
            path = self.general / name
            path.write_text("{}")
            self.assertIn(path.name, self.errors("skills"))
            path.unlink()
        rel = "skills/review-change/SKILL.md"
        path = self.general / rel
        path.chmod(0o755)
        self.assertIn(rel, self.errors("skills"))
        files = check.inventory(self.root)["2"]["files"]
        self.assertTrue(files[rel]["executable"])
        self.assertEqual(files[".agents/skills/review-change"],
                         {"type": "link", "target": "../../skills/review-change"})

    def test_swapped_router_triggers(self):
        router = self.general / ".agents/README.md"
        first, second = "Fixed-diff read-only review", "Continuation or handoff"
        swapped = router.read_text().replace(first, "{temporary}").replace(second, first)
        router.write_text(swapped.replace("{temporary}", second))
        self.assertIn("review-change", self.errors("skills"))
        self.assertIn("task-handoff", self.errors("skills"))

    def test_resources_router_and_new_consumer(self):
        self.assertEqual(self.errors("skills"), "")
        refs = self.general / "skills/address-review/references"
        (refs / "feedback-triage.md").unlink()
        (refs / "extra.md").write_text("extra")
        router = self.general / ".agents/README.md"
        router.write_text(router.read_text().replace("[address-review]", "[unknown]"))
        (self.general / "skills/unused").mkdir()
        errors = self.errors("skills")
        for name in ("feedback-triage.md", "extra.md", ".agents/README.md", "unused"):
            self.assertIn(name, errors)

    def test_source_checks_stay_in_collection(self):
        self.assertEqual(self.errors("skills"), "")
        for profile in catalog.profiles(self.root).values():
            self.assertFalse(list(profile.rglob("*.py")), profile)
            self.assertNotIn("ai-sources", (profile / "Makefile").read_text())
        skill = self.general / "skills/configure-sources"
        shutil.copytree(self.root / "stores/skills/configure-sources/scripts", skill / "scripts")
        (skill / "references/validation-cases.md").unlink()
        errors = self.errors("skills")
        for name in ("scripts/sources.py", "scripts/test_sources.py", "validation-cases.md"):
            self.assertIn(name, errors)

    def test_python_cache_is_local_to_store(self):
        source = self.root / "stores/skills/configure-sources"
        cache = source / "scripts/__pycache__"
        cache.mkdir(exist_ok=True)
        artifact = cache / "sources.cpython-312.pyc"
        artifact.write_bytes(b"cache")
        (source / "scripts/another_helper.py").write_text("pass")
        (source / "references/old.pyc").write_bytes(b"cache")
        self.assertEqual(self.errors("skills"), "")
        dest = self.general / "skills/configure-sources" / artifact.relative_to(source)
        dest.parent.mkdir(parents=True)
        shutil.copyfile(artifact, dest)
        self.assertIn(str(dest), self.errors("skills"))

    def test_pointer_files_and_wrong_aliases(self):
        for client, target in ((".agents", None), (".claude", "../../skills/review-change")):
            alias = self.general / client / "skills/address-review"
            alias.unlink()
            if target:
                alias.symlink_to(target)
            else:
                alias.write_text("../../skills/address-review")
            self.assertIn(str(alias), self.errors("skills"))
            alias.unlink()
            alias.symlink_to("../../skills/address-review")

    def test_external_links_and_absolute_aliases(self):
        for target in ("../README.md", self.general / "AGENTS.md"):
            path = self.general / "alias"
            path.symlink_to(target)
            with self.assertRaises(ValueError):
                catalog.check_paths(self.general)
            path.unlink()

    def test_broken_route_anchor_and_parent(self):
        guide = self.general / "guide.md"
        guide.write_text("[out](../README.md)\n[anchor](AGENTS.md#absent)\n"
                         "[missing](missing.md)\n```\n[test](example.md)\n```\n")
        self.assertEqual(len(check.local_checks(self.general)), 3)

    def test_profile_readme_reaches_nested_guides(self):
        lab = catalog.profiles(self.root)[3]
        for name in ("README.md", "docs/README.md", "docs/orchestration/README.md",
                     "docs/orchestration/analysis.md", "docs/orchestration/examples/local-pilot.md"):
            self.assertTrue((lab / name).is_file(), name)
        self.assertEqual(check.local_checks(lab), [])
        orphan = lab / "docs/orchestration/examples/extra.md"
        orphan.write_text("# Example\n")
        self.assertEqual(check.local_checks(lab), [f"{orphan}: нет пути из docs/README.md"])

    def test_agent_routes_cannot_replace_the_developer_index(self):
        lab = catalog.profiles(self.root)[3]
        index = lab / "docs/README.md"
        index.write_text(index.read_text().replace("(orchestration/README.md)", "(workflow.md)"))
        route = lab / ".agents/profile.md"
        route.write_text(route.read_text() + "\n[Lab](../docs/orchestration/README.md)\n")
        self.assertIn("orchestration/README.md: нет пути", "\n".join(check.local_checks(lab)))
        overview = self.general / "README.md"
        overview.write_text(overview.read_text().replace("(docs/README.md)", "(docs/setup.md)"))
        self.assertIn("нет ссылки на docs/README.md", "\n".join(check.local_checks(self.general)))

    def test_archived_links_still_require_the_current_page_and_section(self):
        source = self.root / "reference/sources/31-example.md"
        source.parent.mkdir()
        lab = catalog.profiles(self.root)[3]
        old = f"../../profiles/{lab.name}/dev_doc/README.md"
        source.write_text(f"[usage]({old}#локальные-счётчики)\n[missing]({old}#absent)\n")
        self.assertEqual(len(check.links([source], self.root)), 2)
        with redirect_stdout(io.StringIO()):
            errors = check.links([source], self.root, history=True)
            self.assertEqual(len(errors), 1)
            self.assertIn("#absent", errors[0])
            (lab / "docs/orchestration/counters.md").unlink()
            self.assertEqual(len(check.links([source], self.root, history=True)), 2)

    def test_new_references_must_use_current_links(self):
        for folder, name in (("sources", "32-example.md"), ("template-updates", "2026-12-29-example.md"),
                             ("sources", "README.md")):
            source = self.root / "reference" / folder / name
            source.parent.mkdir(exist_ok=True)
            source.write_text(f"[overview](../../profiles/{self.general.name}/AGENTS_README.md)\n")
            self.assertEqual(len(check.links([source], self.root, history=True)), 1)

    def test_evaluation_work_must_be_outside_the_entire_collection(self):
        work = self.root / "work"
        with self.assertRaises(ValueError):
            catalog.copy_for_evaluation(self.general, work)
        self.assertFalse(work.exists())

    def test_stale_metadata(self):
        self.assertEqual(check.metadata(self.root), [])
        path = self.general / "README.md"
        path.write_text(path.read_text().replace("| Состав |", "| skipped |"))
        problems = "\n".join(check.metadata(self.root))
        self.assertIn(f"{self.general.name}/README.md", problems)

    def test_catalog_lists_each_profile_once(self):
        path = self.root / "README.md"
        text = path.read_text()
        row = next(line for line in text.splitlines() if f"{self.general.name}/README.md" in line)
        for replacement in ("", row + "\n" + row):
            path.write_text(text.replace(row, replacement))
            self.assertEqual(check.metadata(self.root), ["README.md: проверьте список профилей"])

    def test_inventory_links_every_passport_to_its_recipe(self):
        text = check.render(check.inventory(self.root))
        for recipe in (self.root / "stores/recipes").glob("*/profile.toml"):
            slug = recipe.parent.name
            row, = (line for line in text.splitlines() if f"-agent-rules-{slug}/README.md" in line)
            for name in ("profile.toml", "profile.md", "route.md"):
                self.assertIn(f"](../stores/recipes/{slug}/{name})", row)

    def test_generation_preserves_inventory_when_shared_rules_diverge(self):
        inventory = self.root / check.OUTPUT
        stale = inventory.read_bytes() + b"stale\n"
        inventory.write_bytes(stale)
        policy = self.general / ".agents/execution.md"
        policy.write_text(policy.read_text() + "\nLocal change.\n")
        errors = check.run(self.root, "gen")
        self.assertIn(".agents/execution.md", "\n".join(errors))
        self.assertEqual(inventory.read_bytes(), stale)

    def test_catalog_must_list_known_profiles(self):
        path = self.root / "stores/roles/README.md"
        path.write_text(path.read_text().replace("| 3 |", "| 3, 999 |"))
        with self.assertRaises(ValueError):
            self.errors("roles")

    def test_generation_is_explicit_and_idempotent(self):
        path = self.root / check.OUTPUT
        before = path.read_bytes()
        path.write_bytes(before + b"stale\n")
        self.assertTrue(check.run(self.root, "gen-check"))
        with redirect_stdout(io.StringIO()) as out:
            self.assertFalse(check.run(self.root, "gen-diff"))
            self.assertIn("-stale", out.getvalue())
            self.assertEqual(path.read_bytes(), before + b"stale\n")
            self.assertFalse(check.run(self.root, "gen"))
            self.assertEqual(path.read_bytes(), before)
            stamp = path.stat().st_mtime_ns
            self.assertFalse(check.run(self.root, "gen"))
            self.assertEqual(path.stat().st_mtime_ns, stamp)
        path.write_text("manual edit")
        with self.assertRaises(ValueError):
            check.run(self.root, "gen")
        self.assertEqual(path.read_text(), "manual edit")
        path.unlink()
        path.symlink_to(self.root / "README.md")
        with self.assertRaises(ValueError):
            check.run(self.root, "gen")

    def test_inactive_registry_and_independent_provider_cards(self):
        target = self.general / ".agents/sources.toml"
        shutil.copyfile(self.general / ".agents/sources.example.toml", target)
        self.assertTrue(check.local_checks(self.general))
        store = self.root / "stores/integrations"
        self.assertEqual(check.provider_checks(self.root), [])
        guide = store / "jira/INTEGRATION.md"
        guide.write_text("[depends on neighbor](../gitlab/README.md)")
        self.assertTrue(check.provider_checks(self.root))
        shutil.copyfile(store / "files/sources.example.toml", store / "jira/sources.example.toml")
        guide.write_text("Self contained")
        self.assertTrue(check.provider_checks(self.root))
