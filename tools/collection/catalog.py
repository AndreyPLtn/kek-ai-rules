"""Validate store metadata and its portable consumers."""
import os
import re
import shutil
import tomllib
from pathlib import Path

import yaml

import paths
import recipes


def loader(name):
    return (f"Before doing any work, read .agents/roles/{name}.md relative to the project root "
            "and follow its instructions.")


def profiles(root):
    return profiles_in(root / paths.PROFILES)


def profiles_in(base):
    found = {}
    for folder in paths.profile_dirs(base):
        number = int(folder.name.split("-")[0])
        if number in found:
            raise ValueError(f"{folder}: неверный или повторный профиль")
        found[number] = folder
    if not found:
        raise ValueError(f"{base}: профили отсутствуют")
    return found


def catalog(root, kind, ids):
    specs = recipes.load(root)
    if {n: p.name for n, p in ids.items()} != {n: s["output"] for n, s in specs.items()}:
        raise ValueError("Состав профилей расходится с рецептами")
    path = paths.store(root, kind) / "README.md"
    if recipes.catalog_text(root, kind, specs) != path.read_text():
        raise ValueError(f"{path}: проверьте состав профилей через make ai-diff")
    return recipes.membership(specs, kind)


def skill_header(path, header):
    # Inspect the two string pairs before a YAML mapping can merge or overwrite keys.
    node = yaml.compose(header, Loader=yaml.SafeLoader)
    if (not isinstance(node, yaml.MappingNode) or node.tag != yaml.SafeLoader.DEFAULT_MAPPING_TAG
            or len(node.value) != 2
            or not all(isinstance(item, yaml.ScalarNode) and item.tag == yaml.SafeLoader.DEFAULT_SCALAR_TAG
                       for pair in node.value for item in pair)):
        raise ValueError(f"{path}: нужны только строковые поля name и description по одному разу")
    return {key.value: value.value for key, value in node.value}


def fields(path, name):
    if path.is_symlink():
        raise ValueError(f"{path}: нужен локальный файл инструкции")
    lines = path.read_text().splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        raise ValueError(f"{path}: отсутствует заголовок")
    end = lines.index("---", 1)
    header = "\n".join(lines[1:end])
    try:
        data = skill_header(path, header) if path.name == "SKILL.md" else yaml.safe_load(header)
    except yaml.YAMLError as exc:
        raise ValueError(f"{path}: неверный YAML в заголовке") from exc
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
    # A flat export may have any name. Only a collection has a sibling recipe manifest.
    base = profile.parent.resolve()
    boundary = base.parent if (base.parent / paths.MANIFEST).is_file() else base
    target = work.resolve()
    if target.is_relative_to(paths.ROOT) or target.is_relative_to(boundary):
        raise ValueError("Выберите новый каталог вне коллекции")

    criteria = paths.evaluation_path(profile)

    def exclude(folder, _names):
        return [criteria.name] if Path(folder) == profile / criteria.parent else []

    shutil.copytree(profile, work, symlinks=True, ignore=exclude)


def check_package(profile):
    """Only for collection exports. Applications retain their own client configuration."""
    for folder, allowed in {
        "": {"AGENTS.md", paths.PROFILE_README.name, "CLAUDE.md", "Makefile", "skills",
             paths.PROFILE_DOCS.name, ".agents", ".codex", ".claude"},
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
            if rel.parts[0] in (".agents", paths.PROFILE_DOCS.name) and rel.as_posix() != ".agents/sources.example.toml":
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
        if not path.is_file():
            continue
        if source:
            if rel.as_posix() == "README.md" or rel.suffix in (".pyc", ".pyo"):
                continue
            if folder.name == "configure-sources" and rel.parts[0] == "scripts" and rel.suffix == ".py":
                continue
            reference = (rel.parts[0] == "references" and rel.suffix == ".md" and "__pycache__" not in rel.parts
                         and not any(part.startswith(".") for part in rel.parts))
            if rel.as_posix() != "SKILL.md" and not reference:
                raise ValueError(f"{path}: незаявленный ресурс навыка")
            if path.stat().st_mode & 0o111:
                raise ValueError(f"{path}: исполняемый файл навыка")
        result[rel] = path.read_bytes()
    return result


def compare(root, profile, kind, names, spec):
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
        common = recipes.triggers(root, spec)
        for task, name, _ in rows:
            if name in common and task != common[name]:
                errors.append(f"{profile.name}/.agents/README.md: проверьте условие {name}")
    for name in sorted(names):
        source = paths.store(root, kind) / name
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
    specs = recipes.load(root)
    catalogs = {kind: catalog(root, kind, installed) for kind in kinds}
    errors = []
    for number, p in installed.items():
        try:
            check_paths(p)
            check_package(p)
            for kind, entries in catalogs.items():
                errors.extend(compare(root, p, kind, members(entries, number), specs[number]))
        except (OSError, ValueError, RuntimeError) as exc:
            errors.append(f"{p.name}: {exc}")
    return errors
