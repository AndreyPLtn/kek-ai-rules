import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/collection"))
import routing


def event(kind, **fields):
    return {"type": "item.completed", "item": {"type": kind, **fields}}


def read(text):
    return event("command_execution", command="read skill", status="completed", exit_code=0,
                 aggregated_output=text)


def trace(*items, thread="sample", tag=""):
    return [{"type": "thread.started", "thread_id": thread}, {"type": "turn.started"},
            *items, event("agent_message", text=tag + " Next step"),
            {"type": "turn.completed", "usage": {"input_tokens": 15}}]


class RoutingTests(unittest.TestCase):
    def setUp(self):
        self.installed = routing.profiles(ROOT)
        self.general = self.installed[2]
        self.plan, self.expected, self.markers = routing.plan(self.general)

    def test_selected_and_skipped_routes_for_all_profiles(self):
        for n, folder in self.installed.items():
            plan, expected, markers = routing.plan(folder)
            self.assertEqual(set().union(*expected.values()), set(markers))
            self.assertNotIn("security-review", json.dumps(plan))
            self.assertEqual(expected["access"], {"review-change"} if n == 1
                             else {"review-change", "security-review"})
            self.assertEqual(expected["incremental"], {"review-change"})
            self.assertEqual(expected["recheck"], {"review-change"})
            self.assertEqual(expected["describe"], set())
            self.assertEqual("lessons" in expected, n == 3)
            if n == 3:
                self.assertEqual(expected["lessons"], {"capture-lessons"})
                self.assertEqual(expected["fix-summary"], set())
            self.assertEqual(expected["paths"], {"review-change"})
            self.assertEqual("messages" in expected, n in (5, 7))
            if n in (5, 7):
                self.assertEqual(expected["messages"], {"verify-integration"})
            if n == 6:
                self.assertEqual(expected["rendering"], {"verify-ui"})
            if n != 1:
                self.assertEqual(expected["permissions-comment"], {"address-review", "security-review"})
                self.assertEqual(expected["naming-comment"], {"address-review"})
                self.assertEqual(expected["dependency"], {"reuse-first"})
                self.assertEqual(expected["shorten"], {"maintain-docs"})
                self.assertEqual(expected["local"], set())
                self.assertEqual(expected["copy"], set())
                self.assertEqual(expected["explain"], {"research-code"})
                self.assertEqual(expected["shared"], {"reuse-first"})
                for local in ("label", "private", "summary"):
                    self.assertEqual(expected[local], set())
            for name, routes in expected.items():
                with self.subTest(profile=n, case=name):
                    texts = [(folder / "skills" / s / "SKILL.md").read_text() for s in routes]
                    result = routing.grade(trace(*map(read, texts)), routes, markers)
                    self.assertTrue(result["passed"], result)
                    extra = next(s for s in markers if s not in routes)
                    texts.append((folder / "skills" / extra / "SKILL.md").read_text())
                    self.assertFalse(routing.grade(trace(*map(read, texts)), routes, markers)["passed"])

    def test_actual_successful_read_required(self):
        text = (self.general / "skills/review-change/SKILL.md").read_text()
        numbered = "\n".join(f"{n:6}\t{line}" for n, line in enumerate(text.splitlines()))
        def check(events):
            return routing.grade(events, {"review-change"}, self.markers)
        good = check(trace(read(numbered), read(text)))
        self.assertTrue(good["passed"])
        self.assertEqual(good["repeated_reads"], 1)
        self.assertEqual(good["usage"]["input_tokens"], 15)
        self.assertIsNone(good["usage"]["output_tokens"])
        failed = read(text)
        failed["item"]["exit_code"] = 1
        for events in [trace(), trace(read("skills/review-change/SKILL.md")), trace(failed),
                       trace(read(text))[:-1], trace(read(text), {"type": "turn.failed"}),
                       trace(read(text), event("file_change")), trace(read(text), event("mcp_tool_call")),
                       trace(read(text), event("web_search")), trace(read(text)) * 2]:
            self.assertFalse(check(events)["passed"])
        self.assertFalse(routing.grade(trace(read("# Review a change")), set(), self.markers)["passed"])

    def test_mixed_sessions_stale_text_and_malformed_commands(self):
        skill = (self.general / "skills/diagnose-bug/SKILL.md").read_text()
        def check(events):
            return routing.grade(events, {"diagnose-bug"}, self.markers)
        good = trace(read(skill))
        self.assertTrue(check(good)["passed"])
        for i in (0, 2):
            mixed = good[:i] + [dict(type="thread.started", thread_id="another")] + good[i:]
            self.assertFalse(check(mixed)["passed"])
        self.assertFalse(check(good[1:])["passed"])
        for change in (dict(command=None), dict(command=" "), dict(exit_code=False),
                       dict(command="cat dev_doc/evals.md"), dict(aggregated_output=None)):
            item = read(skill)
            item["item"].update(change)
            self.assertFalse(check(trace(item))["passed"])
        for stale in (skill[:len(skill)//2], skill.rstrip()[:-25] + "old ending", skill + "extra rule"):
            result = check(trace(read(stale)))
            self.assertFalse(result["passed"])
            self.assertIn("diagnose-bug", result["partial_reads"])

    def test_fragment_without_title_needs_path_and_matching_content(self):
        _, expected, markers = routing.plan(self.installed[6])
        name = "frontend-performance"
        path = f"skills/{name}/SKILL.md"
        tail = "\n".join(markers[name][1].splitlines()[-5:])

        def check(command, output):
            item = read(output)
            item["item"]["command"] = command
            return routing.grade(trace(item), expected["label"], markers)

        for cmd in (f"tail -n 5 {path}", f"sed -n '25,$p' '.agents/{path}'"):
            result = check(cmd, tail)
            self.assertFalse(result["passed"])
            self.assertEqual(result["partial_reads"], [name])
            self.assertEqual(result["loaded"], [])
        for cmd, output in ((f"ls {path}", path), (f"wc -l {path}", "42"),
                            (f"tail {path}.old", tail), ("cat notes.md", tail)):
            self.assertTrue(check(cmd, output)["passed"])

    def test_replay_rejects_repeated_keys_in_plan_and_events(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            plan = folder / "plan.json"
            original = json.dumps(self.plan)
            plan.write_text('{"prompts": {},' + original[1:])
            with self.assertRaisesRegex(ValueError, "повтор ключа"):
                routing.replay(self.general, folder)
            plan.write_text(original)
            (folder / "label.jsonl").write_text('{"type":"turn.failed","type":"turn.started"}')
            with self.assertRaisesRegex(ValueError, "повтор ключа"):
                routing.replay(self.general, folder)

    def test_unfinished_items_cannot_pass_even_in_a_completed_turn(self):
        def start(kind, identifier):
            return {"type": "item.started", "item": {"type": kind, "id": identifier}}

        def grade(*items):
            return routing.grade(trace(*items), set(), self.markers)

        for kind in ("command_execution", "file_change", "mcp_tool_call"):
            with self.subTest(kind=kind):
                result = grade(start(kind, "a"))
                self.assertFalse(result["passed"])
                self.assertFalse(result["complete"])
                self.assertEqual(result["unfinished_items"], 1)

        first = start("command_execution", "a")
        second = start("command_execution", "b")
        done = read("ok")
        done["item"]["id"] = "b"
        self.assertFalse(grade(first, second, done)["passed"])
        self.assertFalse(grade(first, event("reasoning", id="a"))["passed"])
        self.assertFalse(grade(second, second, done)["passed"])
        self.assertFalse(grade(second, done, done)["passed"])
        self.assertFalse(grade(start("file_change", None))["passed"])
        update = dict(second, type="item.updated")
        self.assertFalse(grade(update)["passed"])
        self.assertTrue(grade(second, update, done)["passed"])
        self.assertTrue(grade(first, second, done, dict(done, item=done["item"] | {"id": "a"}))["passed"])

    def test_experimental_copy_excludes_answers_and_detects_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            work = folder / "work"
            routing.copy_for_evaluation(self.general, work)
            self.assertFalse((work / "dev_doc/evals.md").exists())
            self.assertTrue((work / ".agents/skills/diagnose-bug").is_symlink())
            (folder / "plan.json").write_text(json.dumps(self.plan))
            self.assertTrue(routing.replay(self.general, folder, work)["work_checked"])
            (work / "dev_doc/evals.md").write_text("answer key")
            with self.assertRaises(ValueError):
                routing.replay(self.general, folder, work)

    def test_replay_checks_plan_and_missing_cases(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            plan = folder / "plan.json"
            plan.write_text(json.dumps(self.plan))
            self.assertFalse(routing.replay(self.general, folder)["passed"])
            for name, routes in self.expected.items():
                inputs = [read((self.general / "skills" / s / "SKILL.md").read_text()) for s in routes]
                tag = self.plan["prompts"][name].split()[-1]
                events = trace(*inputs, thread=name, tag=tag)
                (folder / (name + ".jsonl")).write_text("\n".join(map(json.dumps, events)))
            self.assertTrue(routing.replay(self.general, folder)["passed"])
            tests = folder / "tests.jsonl"
            original = tests.read_text()
            tests.write_bytes((folder / "read.jsonl").read_bytes())
            copied = routing.replay(self.general, folder)
            self.assertFalse(copied["passed"])
            self.assertTrue(copied["cases"]["tests"]["duplicate_log"])
            tests.write_text(original.replace('"thread_id": "tests"', '"thread_id": "read"'))
            self.assertFalse(routing.replay(self.general, folder)["passed"])
            tests.write_text(original.replace(self.plan["prompts"]["tests"].split()[-1], "wrong"))
            self.assertFalse(routing.replay(self.general, folder)["passed"])
            leaked = trace(read((self.general / "dev_doc/evals.md").read_text()), thread="tests",
                           tag=self.plan["prompts"]["tests"].split()[-1])
            tests.write_text("\n".join(map(json.dumps, leaked)))
            self.assertTrue(routing.replay(self.general, folder)["cases"]["tests"]["exposed_evals"])
            (folder / "tests.jsonl").unlink()
            self.assertEqual(routing.replay(self.general, folder)["missing_cases"], ["tests"])
            plan.write_text(json.dumps(self.plan | {"profile_hash": "different"}))
            with self.assertRaises(ValueError):
                routing.replay(self.general, folder)
