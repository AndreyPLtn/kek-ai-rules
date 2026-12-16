"""Read the human-maintained catalogs and verify their local consumers."""
import os
import re
import shutil
import tomllib
from pathlib import Path

import yaml


def loader(name):
    return (f"Before doing any work, read .agents/roles/{name}.md relative to the project root "
            "and follow its instructions.")


def profiles(root):
    found = {}
    for folder in sorted(root.glob("[1-9]*-agent-rules-*")):
        number = int(folder.name.split("-")[0])
        if number in found or folder.is_symlink() or not folder.is_dir():
            raise ValueError(f"{folder}: неверный или повторный профиль")
        found[number] = folder
    if not found:
        raise ValueError(f"{root}: профили отсутствуют")
    return found


def catalog(root, kind, ids):
    folder = root / (kind + "-store")
    if folder.is_symlink() or (folder / "README.md").is_symlink():
        raise ValueError(f"{folder}: нужен локальный каталог")
    entries = {}
    for line in (folder / "README.md").read_text().splitlines():
        if not line.startswith("| ["):
            continue
        row = re.fullmatch(r"\| \[([a-z0-9]+(?:-[a-z0-9]+)*)\]\(\1/README\.md\) \| .+ \| ([^|]+) \|", line)
        if not row:
            raise ValueError(f"{folder}/README.md: неверная строка {line}")
        name, members = row.groups()
        numbers = []
        for field in members.split(" · ")[0].split(","):
            interval = re.fullmatch(r"(\d+)(?:[–-](\d+))?", field.strip())
            if not interval:
                raise ValueError(f"{folder}: проверьте состав {name}")
            start, end = interval.groups()
            last = int(end or start)
            if int(start) > last or last > max(ids):
                raise ValueError(f"{folder}: неверный диапазон {field}")
            numbers.extend(range(int(start), last + 1))
        if name in entries or len(numbers) != len(set(numbers)) or set(numbers) - set(ids):
            raise ValueError(f"{folder}: повтор или неизвестный профиль у {name}")
        entries[name] = set(numbers)
    actual = {p.name for p in folder.iterdir() if p.is_dir() and not p.name.startswith((".", "__"))}
    if not entries or set(entries) != actual:
        raise ValueError(f"{folder}: проверьте состав каталога {sorted(set(entries) ^ actual)}")
    return entries


def fields(path, name):
    if path.is_symlink():
        raise ValueError(f"{path}: нужен локальный файл инструкции")
    lines = path.read_text().splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        raise ValueError(f"{path}: отсутствует заголовок")
    end = lines.index("---", 1)
    data = yaml.safe_load("\n".join(lines[1:end]))
    if (not isinstance(data, dict) or data.get("name") != name
            or not isinstance(data.get("description"), str) or not data["description"].strip()
            or not any(line.strip() for line in lines[end + 1:])):
        raise ValueError(f"{path}: проверьте name, description и текст инструкции")
    return data


def members(entries, number):
    return {name for name, ids in entries.items() if number in ids}


def entries_at(folder):
    return {f.name for f in folder.iterdir()} if folder.is_dir() else set()


def alias(path, dest):
    if (not path.is_symlink() or os.path.isabs(os.readlink(path))
            or path.resolve(strict=True) != dest.resolve(strict=True)):
        raise ValueError(f"{path}: нужна относительная ссылка на {dest}")


def check_paths(root):
    for path in root.rglob("*"):
        if path.is_symlink():
            if os.path.isabs(os.readlink(path)) or not path.resolve(strict=True).is_relative_to(root):
                raise ValueError(f"{path}: ссылка за пределами профиля или абсолютный путь")
        elif not (path.is_dir() or path.is_file()):
            raise ValueError(f"{path}: недопустимый тип файла")


def copy_for_evaluation(profile, work):
    """Keep local evaluation criteria outside the participant's workspace."""
    check_paths(profile)
    if work.resolve().is_relative_to(profile.parent.resolve()):
        raise ValueError("Выберите новый каталог вне коллекции")

    def exclude(folder, _names):
        return ["evals.md"] if Path(folder) == profile / "dev_doc" else []

    shutil.copytree(profile, work, symlinks=True, ignore=exclude)


def check_package(profile):
    """Only for collection exports. Applications retain their own client configuration."""
    for folder, allowed in {
        "": {"AGENTS.md", "AGENTS_README.md", "CLAUDE.md", "Makefile", "skills",
             "dev_doc", ".agents", ".codex", ".claude"},
        ".codex": {"agents", "config.toml"},
        ".claude": {"agents", "skills"},
    }.items():
        extra = entries_at(profile / folder) - allowed
        if extra:
            raise ValueError(f"{profile / folder}: лишние файлы поставки {sorted(extra)}")
    for path in profile.rglob("*"):
        rel = path.relative_to(profile)
        if path.is_symlink():
            if rel.parts[:-1] not in ((".agents", "skills"), (".claude", "skills"), (".claude", "agents")):
                raise ValueError(f"{path}: незаявленная ссылка")
        elif path.is_file():
            if path.stat().st_mode & 0o111:
                raise ValueError(f"{path}: исполняемый файл в переносимом профиле")
            if rel.parts[0] in (".agents", "dev_doc") and rel.as_posix() != ".agents/sources.example.toml":
                if path.suffix != ".md" or any(part.startswith(".") for part in rel.parts[1:]):
                    raise ValueError(f"{path}: незаявленный ресурс профиля")


def routes(profile):
    return re.findall(r"^\| ([^|\n]+) \| \[([a-z0-9-]+)\]\(skills/([a-z0-9-]+)/SKILL\.md\) \|$",
                      (profile / ".agents/README.md").read_text(), re.M)


def files(folder, source=False):
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError(f"{folder}: ожидается каталог с локальной копией")
    result = {}
    for path in folder.rglob("*"):
        if path.is_symlink():
            raise ValueError(f"{path}: ресурс навыка должен быть локальным файлом")
        rel = path.relative_to(folder)
        if source:
            if rel.as_posix() == "README.md" or "__pycache__" in rel.parts or rel.suffix in (".pyc", ".pyo"):
                continue
            if folder.name == "configure-sources" and rel.as_posix() != "SKILL.md" and rel.parts[0] != "references":
                continue
        if path.is_file():
            result[rel] = path.read_bytes()
    return result


def compare(root, profile, kind, names):
    errors = []
    roles = kind == "roles"
    folders = ({".agents/roles": ".md", ".claude/agents": ".md", ".codex/agents": ".toml"}
               if roles else {"skills": "", ".agents/skills": "", ".claude/skills": ""})
    for folder, ext in folders.items():
        if (profile / folder).is_symlink():
            errors.append(f"{profile.name}/{folder}: нужен локальный каталог")
        diff = entries_at(profile / folder) ^ {name + ext for name in names}
        if diff:
            errors.append(f"{profile.name}/{folder}: проверьте состав {sorted(diff)}")
    if roles:
        config = tomllib.loads((profile / ".codex/config.toml").read_text())
        settings = config.get("agents")
        if (set(config) != {"agents"} or not isinstance(settings, dict)
                or set(settings) != {"enabled", "max_concurrent_threads_per_session", "interrupt_message"}
                or settings["enabled"] is not True or settings["interrupt_message"] is not True
                or type(settings["max_concurrent_threads_per_session"]) is not int
                or settings["max_concurrent_threads_per_session"] < 1):
            errors.append(f"{profile.name}/.codex/config.toml: проверьте настройки поставки")
    else:
        rows = routes(profile)
        if sorted((name, dest) for _, name, dest in rows) != sorted((s, s) for s in names):
            errors.append(f"{profile.name}/.agents/README.md: маршруты не совпадают с каталогом")
        common = {name: task for task, name, _ in routes(profiles(root)[2])}
        if "cross-service-analysis" in names and "research-code" in common:
            common["research-code"] += " within one project"
        for task, name, _ in rows:
            if name in common and task != common[name]:
                errors.append(f"{profile.name}/.agents/README.md: проверьте условие {name}")
    for name in sorted(names):
        source = root / (kind + "-store") / name
        try:
            if source.is_symlink() or not (source / "README.md").is_file():
                raise ValueError(f"{source}: нужен локальный источник и README.md")
            if roles:
                src = source / "ROLE.md"
                meta = fields(src, name)
                dest = profile / ".agents/roles" / (name + ".md")
                if dest.is_symlink() or dest.read_bytes() != src.read_bytes():
                    errors.append(f"{dest}: отличается от {src}")
                alias(profile / ".claude/agents" / dest.name, dest)
                path = profile / ".codex/agents" / (name + ".toml")
                if path.is_symlink():
                    raise ValueError(f"{path}: нужен локальный адаптер")
                data = tomllib.loads(path.read_text())
                if (set(data) != {"name", "description", "developer_instructions"}
                        or data["name"] != name or data["description"] != meta["description"]
                        or not isinstance(data["developer_instructions"], str)
                        or data["developer_instructions"].strip() != loader(name)):
                    errors.append(f"{path}: проверьте поля и инструкцию адаптера роли")
                for target in re.findall(r"(?<![\w./-])(?:skills|\.agents)/[\w./-]+\.md\b", dest.read_text()):
                    path = profile / target
                    if not path.is_file() or not path.resolve().is_relative_to(profile):
                        errors.append(f"{dest}: отсутствует {target}")
            else:
                fields(source / "SKILL.md", name)
                dest = profile / "skills" / name
                expected, actual = files(source, True), files(dest)
                for rel in sorted(expected.keys() | actual.keys()):
                    if expected.get(rel) != actual.get(rel):
                        errors.append(f"{dest / rel}: отличается от {source / rel}")
                for client in (".agents", ".claude"):
                    alias(profile / client / "skills" / name, dest)
        except (ValueError, OSError, RuntimeError, yaml.YAMLError) as exc:
            errors.append(f"{profile.name}/{name}: {exc}")
    return errors


def verify(root, kinds):
    installed = profiles(root)
    catalogs = {kind: catalog(root, kind, installed) for kind in kinds}
    errors = []
    for number, p in installed.items():
        try:
            check_paths(p)
            check_package(p)
            for kind, entries in catalogs.items():
                errors.extend(compare(root, p, kind, members(entries, number)))
        except (OSError, ValueError, RuntimeError) as exc:
            errors.append(f"{p.name}: {exc}")
    return errors
