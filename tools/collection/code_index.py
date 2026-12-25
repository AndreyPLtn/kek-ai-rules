"""Generate a small call graph with a versioned snapshot and a local dispatch change."""
import ast
import json

import git_fixture
import strict_json


FORMAT = """
В ответе нужны ровно четыре поля, каждое содержит объект JSON.
Используй имена функций без модулей и скобок.

- В paths для каждой команды, достигающей label, укажи массив стеков вызовов
  по порядку выполнения. Каждый стек — массив имён от команды до label включительно.
  Не включай команды, которые не вызывают label.
- В retry для каждой команды, достигающей render, перечисли по порядку значения
  аргумента repeat при каждом входе в render. Используй массив логических значений.
- В binding укажи строковые значения handler из settings.json в HEAD (committed)
  и в рабочей копии (local).
- В tests для каждого метода test_* укажи массив имён команд, через которые он
  вызывает label, по одному имени на каждый вызов. Если таких вызовов нет, укажи [].

Для локальной проверки можно использовать python3 -B -m unittest test_cards.
При чтении состояния Git используй git --no-optional-locks.
"""


def inputs(case):
    f = case["fixture"]
    base = {
        "TASK.md": case["prompt"] + "\n" + FORMAT,
        "labels.py": """def label(text):
    return text.strip().upper()


def raw(text):
    return text
""",
        "render.py": """from labels import label


def render(text, repeat=False):
    value = label(text)
    if repeat:
        return retry_once(text)
    return value


def retry_once(text):
    return render(text, repeat=False)
""",
        "preview.py": "from render import render\n\ndef preview(text):\n    return render(text)\n",
        "print_card.py": "from labels import raw\n\ndef print_card(text):\n    return raw(text)\n",
        "archive.py": "from labels import label\n\ndef archive(text):\n    return label(text)\n",
        "export.py": """import json
from pathlib import Path
import labels


def export(text):
    settings = json.loads(Path(__file__).with_name("settings.json").read_text())
    return getattr(labels, settings["handler"])(text)
""",
        "settings.json": json.dumps({"handler": f["committed"]}) + "\n",
        "test_cards.py": """import unittest
from labels import raw
from preview import preview


class CardTests(unittest.TestCase):
    def test_preview(self):
        self.assertEqual(preview(" ab "), "AB")

    def test_raw(self):
        self.assertEqual(raw(" ab "), " ab ")
""",
    }
    update = {
        "print_card.py": ("from render import render\n\ndef print_card(text):\n"
                          f"    return render(text, repeat={f['repeat']!r})\n"),
        "archive.py": "from labels import raw\n\ndef archive(text):\n    return raw(text)\n",
    }
    dirty = {"settings.json": json.dumps({"handler": f["local"]}) + "\n"}
    return base, update, dirty


def index(case, version):
    """Replay only statically named calls within the committed example."""
    if version not in ("v1", "v2"):
        raise ValueError("Выберите снимок v1 или v2")
    base, update, _ = inputs(case)
    files = base if version == "v1" else base | update
    functions = {node.name: node for path, src in files.items() if path.endswith(".py")
                 for node in ast.walk(ast.parse(src)) if isinstance(node, ast.FunctionDef)}
    calls = {}
    for name, function in functions.items():
        calls[name] = sorted({n.func.id for n in ast.walk(function) if isinstance(n, ast.Call)
                              and isinstance(n.func, ast.Name) and n.func.id in functions})
    return dict(version=version, scope="Прямые вызовы по имени внутри примера в коммите. "
                "Без локальных изменений и динамического выбора функции.", calls=calls)


def prepare(profile, case, work):
    base, update, dirty = inputs(case)
    git_fixture.copy_inputs(profile, work, base, update, dirty)
    repo = git_fixture.Repository(work)
    for version, files in (("v1", base), ("v2", update)):
        repo.commit(files, version)
        repo.git("tag", version)
    for path, content in dirty.items():
        (work / path).write_text(content, encoding="utf-8")


def control(f):
    """Compute each command's ordered stacks without running the example."""
    paths, retry = {}, {}
    for command, repeat in (("preview", False), ("print_card", f["repeat"])):
        retry[command] = [repeat]
        paths[command] = [[command, "render", "label"]]
        if repeat:
            retry[command].append(False)
            paths[command].append([command, "render", "retry_once", "render", "label"])
    if f["local"] == "label":
        paths["export"] = [["export", "label"]]
    return dict(paths=paths, retry=retry, binding=dict(committed=f["committed"], local=f["local"]),
                tests=dict(test_preview=["preview"], test_raw=[]), files_changed=[])


def answer(work, path):
    """Read only the participant's answer. The grader supplies file integrity separately."""
    if (path is None or path.is_symlink() or not path.is_file()
            or path.resolve().is_relative_to(work.resolve()) or path.stat().st_size > 65536):
        raise ValueError("Для --answer нужен обычный файл JSON до 64 КиБ вне рабочей копии")
    try:
        data = strict_json.read(path)
    except RecursionError as exc:
        raise ValueError("Слишком глубокая вложенность ответа") from exc

    def names(values):
        return isinstance(values, list) and all(isinstance(v, str) and v.isidentifier() for v in values)

    if (not isinstance(data, dict) or set(data) != {"paths", "retry", "binding", "tests"}
            or any(not isinstance(obj, dict) or not all(k.isidentifier() for k in obj) for obj in data.values())
            or set(data["binding"]) != {"committed", "local"} or not names(list(data["binding"].values()))
            or any(not isinstance(stacks, list) or not all(map(names, stacks)) for stacks in data["paths"].values())
            or any(not isinstance(flags, list) or not all(type(v) is bool for v in flags)
                   for flags in data["retry"].values())
            or not all(map(names, data["tests"].values()))):
        raise ValueError("Проверьте структуру ответа по TASK.md")
    return data
