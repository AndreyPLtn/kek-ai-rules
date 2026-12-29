"""Offline collection checks and deterministic inventory."""
import argparse
import difflib
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path
from urllib.parse import unquote

if sys.version_info < (3, 11):
    sys.exit("Для проверок коллекции нужен Python 3.11+")

try:
    import yaml
except ModuleNotFoundError:
    sys.exit("Для проверок коллекции нужен PyYAML. Проверьте окружение Python.")

import paths as layout
from paths import ROOT
import recipes
from catalog import catalog, check_package, check_paths, compare, members, profiles, verify

sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / layout.STORES / "skills/configure-sources/scripts"))
import sources

OUTPUT = layout.INVENTORY
KINDS = ("roles", "skills")
LINK = re.compile(r"(?:\[[^\]\n]*\]\(\s*|^\s*\[[^\]\n]+\]:\s*)(<[^>\n]+>|[^\s)]+)", re.M)


def markup(path):
    return re.sub(r"^```.*?^```[ \t]*$", "", path.read_text(), flags=re.S | re.M)


def links(files, base, *, history=False):
    errors = []
    moved = 0
    for path in files:
        if path.is_symlink():
            continue
        for link in LINK.findall(markup(path)):
            link = link.strip("<>")
            if re.match(r"(https?://|mailto:)", link):
                continue
            url, _, anchor = unquote(link).partition("#")
            name = url.split("?")[0]
            target = (path.parent / name if name else path).resolve()
            if history and not target.exists():
                replacement = layout.archived_guide(path.relative_to(base), link)
                if replacement:
                    target = (base / replacement).resolve()
                    moved += 1
            if Path(name).is_absolute() or not target.is_relative_to(base) or not target.exists():
                errors.append(f"{path}: недопустимая или отсутствующая цель {link}")
            elif anchor and target.suffix == ".md":
                doc = markup(target)
                anchors = {re.sub(r"[^\w -]", "", head.lower()).replace(" ", "-")
                           for head in re.findall(r"^#+\s+(.+)$", doc, re.M)}
                anchors.update(re.findall(r'<a (?:id|name)="([^"]+)"', doc))
                if anchor not in anchors:
                    errors.append(f"{path}: отсутствует раздел {link}")
    if moved:
        print(f"Архивные ссылки без прямого перехода — {moved}. "
              "Цели и разделы проверяются по новым путям из статьи 32.")
    return errors


def provider_checks(root):
    store = layout.store(root, "integrations")
    check_paths(store)
    index = store / "README.md"
    names = re.findall(r"^\| .*?\]\(([a-z0-9_-]+)/README\.md\)", index.read_text(), re.M)
    folders = [entry for entry in store.iterdir() if entry.is_dir()]
    if not folders or sorted(names) != sorted(entry.name for entry in folders):
        raise ValueError(f"{index}: проверьте список подключений")
    errors = []
    for folder in folders:
        if folder.is_symlink():
            raise ValueError(f"{folder}: нужен самостоятельный каталог")
        check_paths(folder)
        errors.extend(links(folder.rglob("*.md"), folder))
        for name in ("INTEGRATION.md", "README.md"):
            if not (folder / name).read_text().strip():
                errors.append(f"{folder / name}: отсутствует описание")
        with tempfile.TemporaryDirectory() as tmp:
            # Paths in provider examples describe the installed project layout.
            example = Path(tmp) / ".agents/sources.toml"
            example.parent.mkdir()
            shutil.copyfile(folder / "sources.example.toml", example)
            entries = sources.load(example)
        if not any(row["provider"] == folder.name for row in entries.values()):
            errors.append(f"{folder}: пример не содержит свой провайдер")
    return errors


def linked_pages(path):
    for link in LINK.findall(markup(path)):
        url = unquote(link.strip("<>")).partition("#")[0].partition("?")[0]
        if url.endswith(".md") and not re.match(r"\w+:", url):
            yield (path.parent / url).resolve()


def local_checks(p):
    check_paths(p)
    errors = links(p.rglob("*.md"), p)
    # A reader should reach every guide through the index without consulting agent rules.
    docs = p / layout.PROFILE_DOCS
    index = docs / "README.md"
    overview = p / layout.PROFILE_README
    if overview.is_file() and index not in linked_pages(overview):
        errors.append(f"{overview}: нет ссылки на {index.relative_to(p)}")
    queue = [index]
    seen = set()
    while queue:
        path = queue.pop()
        if path in seen or not path.is_file():
            continue
        seen.add(path)
        queue.extend(target for target in linked_pages(path) if target.is_relative_to(docs))
    for doc in docs.rglob("*.md"):
        if doc not in seen:
            errors.append(f"{doc}: нет пути из {index.relative_to(p)}")
    sources.load(p / ".agents/sources.example.toml")
    if (p / ".agents/sources.toml").exists():
        errors.append(f"{p.name}: активный реестр относится к принимающему проекту")
    if "](sources.md)" not in (p / ".agents/README.md").read_text():
        errors.append(f"{p.name}: проверьте маршрут к правилам выбора источника")
    guides = ("README.md", "setup.md", "workflow.md", "composition.md", "terms.md", "sources.md")
    for name in ("AGENTS.md", layout.PROFILE_README, "Makefile", ".agents/README.md",
                 ".agents/workflow.md", ".agents/profile.md", ".agents/execution.md",
                 ".agents/verification.md", ".agents/cohesion-coupling.md", ".agents/sources.md",
                 layout.PROFILE_EVALS, *(layout.PROFILE_DOCS / guide for guide in guides)):
        if not (p / name).is_file() or not (p / name).read_bytes().strip():
            errors.append(f"{p.name}: отсутствует {name}")
    if "@AGENTS.md" not in (p / "CLAUDE.md").read_text().splitlines():
        errors.append(f"{p.name}/CLAUDE.md: отсутствует импорт @AGENTS.md")
    return errors


def portable(root):
    errors = []
    with tempfile.TemporaryDirectory(prefix="portable profiles ") as tmp:
        ps = profiles(root)
        specs = recipes.load(root)
        catalogs = {kind: catalog(root, kind, ps) for kind in KINDS}
        for number, p in ps.items():
            check_paths(p)
            check_package(p)
            # Only one profile is present in the temporary workspace at a time.
            with tempfile.TemporaryDirectory(dir=tmp) as folder:
                copy = shutil.copytree(p, Path(folder) / "project", symlinks=True)
                errors.extend(local_checks(copy))
                for kind, entries in catalogs.items():
                    errors.extend(f"{p.name}: {error}" for error in compare(root, copy, kind, members(entries, number), specs[number]))
    if not errors:
        print(f"Автономные копии проверены — {len(ps)}.")
    return errors


def inventory(root):
    table = {}
    for number, p in profiles(root).items():
        check_paths(p)
        skills = sorted(s.name for s in (p / "skills").iterdir() if s.is_dir())
        table[str(number)] = {
            "profile": p.name,
            "files": {
                f.relative_to(p).as_posix(): (
                    {"type": "link", "target": os.readlink(f)} if f.is_symlink() else
                    {"type": "file", "executable": bool(f.stat().st_mode & 0o111)}
                ) for f in sorted(p.rglob("*")) if f.is_symlink() or f.is_file()
            },
            "roles": sorted(r.stem for r in (p / ".agents/roles").glob("*.md")),
            "adapters": sorted(r.stem for r in (p / ".codex/agents").glob("*.toml")),
            "skills": skills,
            "resources": {name: sorted(str(f.relative_to(p / "skills" / name))
                                        for f in (p / "skills" / name).rglob("*")
                                        if f.is_file() and f.name != "SKILL.md") for name in skills},
        }
    return table


def render(data):
    lines = ["<!-- make ai-gen -->", "# Состав переносимых профилей", "",
             "Проверка из корня коллекции — `make ai-gen-check`. Полный состав адаптеров и ресурсов "
             "доступен через `make -s ai-inventory JSON=1`.", "",
             "| Паспорт | Навыки | Роли | Адаптеры Codex | Рецепт | Специализация | Условие подключения |",
             "| --- | ---: | ---: | ---: | --- | --- | --- |"]
    for number, row in data.items():
        slug = row["profile"].removeprefix(f"{number}-agent-rules-")
        passport = f"../{layout.PROFILES}/{row['profile']}/{layout.PROFILE_README}"
        recipe = f"../{layout.STORES}/recipes/{slug}"
        lines.append(f"| [{number} — {slug}]({passport}) | {len(row['skills'])} | {len(row['roles'])} "
                     f"| {len(row['adapters'])} | [TOML]({recipe}/profile.toml) "
                     f"| [profile.md]({recipe}/profile.md) | [route.md]({recipe}/route.md) |")
    for kind, title in (("skills", "Навыки"), ("roles", "Роли")):
        lines.extend(["", f"## {title}", "", "| Источник | " + " | ".join(data) + " |",
                      "| --- |" + " :---: |" * len(data)])
        for name in sorted({s for row in data.values() for s in row[kind]}):
            cells = ("✓" if name in row[kind] else "—" for row in data.values())
            lines.append(f"| [{name}](../{layout.STORES}/{kind}/{name}/README.md) | " + " | ".join(cells) + " |")
    lines.extend(["", "## Файлы навыков", ""])
    for name, paths in sorted({name: paths for row in data.values()
                               for name, paths in row["resources"].items() if paths}.items()):
        refs = ", ".join(f"[{path}](../{layout.STORES}/skills/{name}/{path})" for path in paths)
        lines.append(f"- `{name}` — {refs}")
    return "\n".join(lines) + "\n"


def metadata(root):
    errors = []
    ps = profiles(root)
    overview = markup(root / "README.md")
    passport_name = re.escape(layout.PROFILE_README.name)
    listed = re.findall(rf"\]\({layout.PROFILES}/(\d+-agent-rules-[\w-]+)/{passport_name}\)", overview)
    if sorted(listed) != sorted(p.name for p in ps.values()):
        errors.append("README.md: проверьте список профилей")
    for p in ps.values():
        expected = [len(list((p / "skills").iterdir())), len(list((p / ".agents/roles").glob("*.md")))]
        passport = (p / layout.PROFILE_README).read_text()
        match = re.search(r"\| Состав \| (\d+) навы\w*, (\d+) рол", passport)
        if not match or list(map(int, match.groups())) != expected:
            errors.append(f"{p.name}/{layout.PROFILE_README}: проверьте числа навыков и ролей {expected}")
    return errors


def generated(root, action):
    path = root / OUTPUT
    if path.parent.is_symlink() or path.is_symlink() or not path.resolve().is_relative_to(root):
        raise ValueError(f"{OUTPUT}: недопустимый путь записи")
    expected = render(inventory(root)).encode()
    current = path.read_bytes() if path.exists() else b""
    if expected == current:
        return []
    if action in ("gen-diff", "diff"):
        sys.stdout.writelines(difflib.unified_diff(current.decode().splitlines(True),
                              expected.decode().splitlines(True), fromfile=str(OUTPUT), tofile=str(OUTPUT)))
    if action == "gen":
        if path.exists() and not current.startswith(b"<!-- make ai-gen -->\n"):
            raise ValueError(f"{OUTPUT}: файл без метки генератора, проверьте его вручную")
        with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
            new = Path(tmp) / path.name
            new.write_bytes(expected)
            new.replace(path)
        print(f"Обновлён {OUTPUT}")
        return []
    return [] if action == "gen-diff" else [f"{OUTPUT}: требуется make ai-gen"]


def run(root, action, as_json=False):
    if action in ("sync", "audit", "check", "diff", "check-portability", "gen"):
        import reconcile
        differences = reconcile.run(root, action)
        if action in ("sync", "audit") or differences:
            return differences
    if action == "doctor":
        print(f"Python {sys.version.split()[0]}, PyYAML {yaml.__version__}")
        for tool in ("git", "make", "codex", "claude", "freehand"):
            print(f"{tool} — {'есть' if shutil.which(tool) else 'нет в PATH'}")
        return [] if shutil.which("git") and shutil.which("make") else ["Для тестов нужны Git и Make"]
    if action == "inventory":
        data = inventory(root)
        print(json.dumps(data, ensure_ascii=False, indent=2) if as_json else render(data), end="\n" if as_json else "")
        return []
    if action == "gen-list":
        print(OUTPUT)
        return []
    if action == "check-portability":
        return portable(root)
    if action in ("check-roles", "check-skills"):
        return verify(root, (action.removeprefix("check-"),))
    if action == "check-links":
        errors = []
    else:
        errors = verify(root, KINDS)
        errors.extend(metadata(root))
    if action in ("check", "diff", "check-links"):
        legacy = root / layout.COLLECTION / "cases.json"
        cases = root / layout.STORES / "evals/cases.json"
        if not legacy.is_symlink() or os.readlink(legacy) != os.path.relpath(cases, legacy.parent) or not legacy.is_file():
            errors.append(f"{legacy}: проверьте ссылку на {cases}")
        for p in profiles(root).values():
            errors.extend(local_checks(p))
        errors.extend(links(root.glob("*.md"), root))
        errors.extend(provider_checks(root))
        # Template links belong to the rendered project and are checked by local_checks.
        for folder in (layout.STORES, layout.PROFILES):
            errors.extend(links([root / folder / "README.md"], root))
        for kind in ("recipes", "rules", "docs", "evals"):
            errors.extend(links([layout.store(root, kind) / "README.md"], root))
        for folder in (".agents", layout.REFERENCE, layout.STORES / "roles", layout.STORES / "skills",
                       layout.STORES / "integrations", "tools"):
            docs = (f for f in (root / folder).rglob("*.md") if f.relative_to(root) != OUTPUT or action == "check-links")
            errors.extend(links(docs, root, history=folder == layout.REFERENCE))
    if action != "check-links" and (not errors or action != "gen"):
        errors.extend(generated(root, action))
    if action == "check" and not errors:
        errors.extend(links([root / OUTPUT], root))
        errors.extend(portable(root))
    return errors


def main():
    parser = argparse.ArgumentParser(description="Сопровождение коллекции профилей")
    parser.add_argument("command", choices=["check", "check-links", "check-roles", "check-skills",
                        "check-portability", "doctor", "diff", "inventory", "gen-list", "gen-check",
                        "gen-diff", "gen", "sync", "audit"])
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        problems = run(args.root.resolve(), args.command, args.json)
    except (OSError, ValueError, RuntimeError, KeyError, yaml.YAMLError) as exc:
        sys.exit(f"Проверка прервана — {exc}")
    if problems:
        sys.exit("\n".join(problems))
    if args.command.startswith("check") or args.command in ("diff", "gen-check"):
        print("Проверка пройдена.")


if __name__ == "__main__":
    main()
