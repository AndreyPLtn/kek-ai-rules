import tempfile
import unittest
from pathlib import Path

from neutrality import issue, private_terms, scan


class NeutralityTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name).resolve() / "collection"
        self.root.mkdir()

    def test_links_code_identifiers_and_names(self):
        host = "demo" + ".internal"
        for value in ("[text](https:" + "//" + host + ")", "`ssh:" + "//user@server/path`",
                      "person@" + host, host, "tickets:" + "//42", "SAMPLE" + "-987",
                      "/home" + "/user/work", "@" + "vendor/service", "ab" * 20,
                      "проект " + "«Пример»", "project " + "Example", "Example " + "LLC",
                      "git@" + "remote:team/repo", "192.0." + "2.1"):
            with self.subTest(value=value):
                self.assertIsNotNone(issue(value, ()))

    def test_tools_and_synthetic_examples(self):
        for value in ("[Guide](../README.md#пример)", "React, GitLab, Jira и Codex",
                      "test@example.org", "git.example.org", "PAY-42", "SHA-256", "@sample/writer"):
            self.assertIsNone(issue(value, ()))

    def test_terms_cover_hidden_files_paths_and_symlinks_without_disclosure(self):
        terms_file = self.root.parent / "terms"
        terms_file.write_text("  FictionalWord  \n\n")
        terms = private_terms(self.root, terms_file)
        hidden = self.root / ".config"
        hidden.mkdir()
        (hidden / "note.md").write_text("```\nfictional%57ord\n```\n")
        (hidden / "fictionalword.txt").write_text("")
        (hidden / "alias").symlink_to("fictionalword.txt")
        (hidden / "outside").symlink_to(self.root.parent, target_is_directory=True)
        errors = list(scan(self.root, terms))
        self.assertEqual(len(errors), 4)
        self.assertIn(".config/note.md:2", "\n".join(errors))
        self.assertNotIn("fictional", str(errors).casefold())
        (self.root / "stores/recipes").mkdir(parents=True)
        self.assertEqual(list(scan(self.root, terms, stores_only=True)), [])

    def test_missing_empty_or_linked_stores_cannot_pass(self):
        stores = self.root / "stores"
        with self.assertRaises(ValueError):
            list(scan(self.root, stores_only=True))
        stores.mkdir()
        with self.assertRaises(ValueError):
            list(scan(self.root, stores_only=True))
        stores.rename(self.root / "other")
        (self.root / "other/docs").mkdir()
        stores.symlink_to("other", target_is_directory=True)
        with self.assertRaises(ValueError):
            list(scan(self.root, stores_only=True))

    def test_unknown_content_and_store_checks(self):
        store = self.root / "stores/docs/templates"
        store.mkdir(parents=True)
        (store / "guide.md").write_text("```\n" + "EXAMPLE" + "-123\n```")
        (store / "data.bin").write_bytes(b"\x00\xff")
        (self.root / "README.md").write_text("EXAMPLE" + "-123")
        self.assertEqual(len(list(scan(self.root, stores_only=True))), 2)
        self.assertEqual(len(list(scan(self.root))), 3)

    def test_explicit_terms_file_must_be_external_and_readable(self):
        local = self.root / "terms"
        local.write_text("word")
        empty = self.root.parent / "empty"
        empty.touch()
        for path in (local, empty, self.root.parent / "missing"):
            with self.assertRaises(ValueError):
                private_terms(self.root, path)
