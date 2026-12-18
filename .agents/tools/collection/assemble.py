"""Build standalone profiles exclusively from validated store inputs."""
import argparse
import json
import re
import sys
import tempfile
import tomllib
from pathlib import Path

import catalog
import check
import recipes

BASE = ("AGENTS.md", "CLAUDE.md", "Makefile", "execution.md", "cohesion-coupling.md",
        "sources.md", "verification.md", "verification/cleanup.md", "verification/conflicts.md")
STORES = ("profiles", "rules", "docs", "evals", "roles", "skills", "integrations")
EXAMPLES = ("jira", "confluence", "gitlab")


def plural(n, forms):
    form = 2 if 11 <= n % 100 <= 14 else 0 if n % 10 == 1 else 1 if n % 10 in (2, 3, 4) else 2
    return f"{n} {forms[form]}"


def validate_sources(root):
    for kind in STORES:
        store = root / (kind + "-store")
        if store.is_symlink() or not store.is_dir():
            raise ValueError(f"{store}: нужен локальный каталог")
        for path in store.rglob("*"):
            if path.is_symlink() or not (path.is_dir() or path.is_file()):
                raise ValueError(f"{path}: нужен локальный источник")
    return recipes.load(root)


def render(root, spec, dest, providers=(), used=None):
    """Write once to an empty staging directory. Never merge competing owners."""
    if used is None:
        used = set()
    roles, skills = spec["roles"], spec["skills"]
    rules, docs = root / "rules-store", root / "docs-store"
    evaluation = root / "evals-store"
    profile = root / "profiles-store" / spec["slug"]
    integrations = root / "integrations-store"
    used.add(profile / "profile.toml")
    dest.mkdir()

    def source(path):
        used.add(path)
        return recipes.read(path)

    def template(path, **values):
        text = source(path)
        slots = re.findall(r"{{(\w+)}}", text)
        if sorted(slots) != sorted(values):
            raise ValueError(f"{path}: проверьте поля шаблона {slots}")
        # Paragraph slots own their separator, including when a profile omits a fragment.
        def substitute(match):
            key = match[1]
            value = str(values[key])
            if not value:
                return ""
            if key in ("guide", "links", "workflow"):
                return "\n" + value.strip("\n")
            if key in ("security", "setup"):
                return value.strip("\n") + "\n\n"
            return value

        return re.sub(r"{{(\w+)}}", substitute, text).rstrip("\n") + "\n"

    def write(rel, data):
        path = dest / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists() or path.is_symlink():
            raise ValueError(f"{rel}: конфликт источников")
        with path.open("xb") as stream:
            stream.write(data if isinstance(data, bytes) else data.encode())

    for rel in BASE:
        target = rel if rel in ("AGENTS.md", "CLAUDE.md", "Makefile") else ".agents/" + rel
        write(target, source(rules / "base" / rel))
    for kind, store, folder in (("rules", rules, ".agents"), ("docs", docs, "dev_doc")):
        for rel in spec[kind]:
            write(Path(folder) / rel, source(store / "extensions" / rel))
    workflow = spec["workflow"]
    write(".agents/workflow.md", source(rules / "workflows" / (workflow + ".md")))
    write(".agents/profile.md", source(profile / "profile.md"))
    rows = "".join(f"| {task} | [{name}](skills/{name}/SKILL.md) |\n"
                   for name, task in recipes.triggers(root, spec).items())
    write(".agents/README.md", template(rules / "router.md", rows=rows, route=source(profile / "route.md")))
    capacity = source(rules / "team-capacity.txt") if spec.get("capacity") == "team" else ""
    write(".codex/config.toml", template(rules / "config.toml.in", capacity=capacity, threads=spec["threads"]))
    example = source(integrations / "example-header.txt").rstrip("\n") + "\n" + "\n\n".join(
        source(integrations / name / "sources.example.toml").rstrip("\n") for name in EXAMPLES) + "\n"
    write(".agents/sources.example.toml", example)

    def fragment(key):
        name = spec["fragments"].get(key)
        return source(docs / "fragments" / (name + ".md")) if name else ""

    counts = (plural(len(skills), ("навык", "навыка", "навыков")) + ", " +
              plural(len(roles), ("роль", "роли", "ролей")))
    templates = docs / "templates"
    write("AGENTS_README.md", template(templates / "passport.md", title=spec["title"],
          purpose=spec["purpose"], difference=spec["difference"], counts=counts, guide=fragment("guide"),
          security=source(docs / "fragments/security.md") if "security-review" in skills else ""))
    write("dev_doc/README.md", template(templates / "index.md", rows=fragment("rows"), links=fragment("links")))
    write("dev_doc/composition.md", source(templates / "composition.md"))
    for name in ("terms", "setup", "workflow", "sources"):
        value = (source(docs / "fragments" / (workflow + "-sources.md"))
                 if name == "sources" else fragment(name))
        write(f"dev_doc/{name}.md", template(templates / (name + ".md"), **{name: value}))

    matrix = tomllib.loads(source(evaluation / "matrix.toml"))
    text = ""
    for key in spec["matrix"]:
        if not isinstance(matrix.get(key), str) or not matrix[key].strip():
            raise ValueError(f"evals-store/matrix.toml: отсутствует {key}")
        text += matrix[key]
    for key in spec["evals"]:
        part = source(evaluation / "blocks" / (key + ".md"))
        text += ("" if part.startswith("- ") else "\n") + part
    write("dev_doc/evals.md", text)

    sections = tomllib.loads(source(docs / "sections.toml"))
    if set(sections) != {"setup", "sources", "evals"}:
        raise ValueError("docs-store/sections.toml: проверьте список документов")
    for name, headings in sections.items():
        document = dest / "dev_doc" / (name + ".md")
        parts = re.split(r"^## (.+)$", check.markup(document), flags=re.M)
        if not isinstance(headings, list) or not headings:
            raise ValueError(f"{name}: нет обязательных разделов")
        for heading in headings:
            found = [body for title, body in zip(parts[1::2], parts[2::2]) if title == heading]
            if len(found) != 1 or not found[0].strip():
                raise ValueError(f"{document}: нужен один непустой раздел {heading}")

    for skill in skills:
        folder = root / "skills-store" / skill
        for rel, content in catalog.files(folder, source=True).items():
            write(Path("skills") / skill / rel, content)
        for client in (".agents", ".claude"):
            alias = dest / client / "skills" / skill
            alias.parent.mkdir(parents=True, exist_ok=True)
            alias.symlink_to("../../skills/" + skill)
    for role in roles:
        path = root / "roles-store" / role / "ROLE.md"
        description = catalog.fields(path, role)["description"]
        write(f".agents/roles/{role}.md", path.read_bytes())
        alias = dest / ".claude/agents" / (role + ".md")
        alias.parent.mkdir(parents=True, exist_ok=True)
        alias.symlink_to(f"../../.agents/roles/{role}.md")
        write(f".codex/agents/{role}.toml",
              f'name = "{role}"\ndescription = {json.dumps(description, ensure_ascii=False)}\n'
              f'developer_instructions = """\n{catalog.loader(role)}\n"""\n')
    if providers:
        allowed = {p.name for p in integrations.iterdir() if p.is_dir()}
        if len(set(providers)) != len(providers) or set(providers) - allowed:
            raise ValueError("Неизвестное или повторное подключение")
        for name in providers:
            write(f".agents/integrations/{name}/INTEGRATION.md", source(integrations / name / "INTEGRATION.md"))
    catalog.check_package(dest)
    errors = check.local_checks(dest)
    for kind in check.KINDS:
        errors.extend(catalog.compare(root, dest, kind, set(spec[kind]), spec))
    if errors:
        raise ValueError("\n".join(errors))


def export(root, out, number=None, providers=()):
    if out.exists() or out.is_symlink() or out.resolve().is_relative_to(root.resolve()):
        raise ValueError("Выберите новый каталог вне коллекции")
    specs = validate_sources(root)
    if providers and number is None:
        raise ValueError("Выберите подключения при сборке отдельного профиля")
    if number is not None and number not in specs:
        raise ValueError("Неизвестный профиль")
    if providers:
        errors = check.provider_checks(root)
        if errors:
            raise ValueError("\n".join(errors))
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        dest = Path(tmp) / "bundle"
        if number is None:
            dest.mkdir()
            build_all(root, specs, dest)
        else:
            render(root, specs[number], dest, providers)
        if out.exists() or out.is_symlink():
            raise ValueError("Каталог назначения уже существует")
        dest.rename(out)
    return specs


def build_all(root, specs, dest):
    used = set()
    for kind in check.KINDS:
        recipes.catalog_text(root, kind, specs)
    for spec in specs.values():
        render(root, spec, dest / spec["output"], used=used)
    auxiliary = {"rules": set(), "docs": set(), "profiles": {"manifest.json"},
                 "evals": {"cases.json", "routing.json"}}
    for kind, allowed in auxiliary.items():
        store = root / (kind + "-store")
        extras = {path for path in store.rglob("*") if path.is_file() and path not in used
                  and path.relative_to(store).as_posix() not in allowed | {"README.md"}}
        if extras:
            raise ValueError(f"Нет потребителя: {sorted(str(p.relative_to(root)) for p in extras)}")
    rows = set(tomllib.loads(recipes.read(root / "evals-store/matrix.toml")))
    unused = rows - {key for spec in specs.values() for key in spec["matrix"]}
    if unused:
        raise ValueError(f"Лишние группы проверок {sorted(unused)}")


def assemble(root, number, out, providers):
    spec = export(root, out, number, providers)[number]
    return {kind: sorted(spec[kind]) for kind in check.KINDS} | {"integrations": sorted(providers)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Собрать переносимые профили из каталогов")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--profile", type=int)
    group.add_argument("--all", action="store_true")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--integrations", default="")
    args = parser.parse_args()
    try:
        if args.all:
            if args.integrations:
                raise ValueError("Выберите подключения при сборке отдельного профиля")
            if args.out:
                export(check.ROOT, args.out)
                print(f"Профили собраны в {args.out}")
            else:
                with tempfile.TemporaryDirectory() as tmp:
                    specs = export(check.ROOT, Path(tmp) / "profiles")
                    print(f"Временная сборка проверена — {len(specs)} профилей.")
        elif not args.out:
            raise ValueError("Укажите OUT")
        else:
            providers = args.integrations.split(",") if args.integrations else []
            print(json.dumps(assemble(check.ROOT, args.profile, args.out, providers), ensure_ascii=False))
    except (ValueError, KeyError, RuntimeError, OSError, check.yaml.YAMLError) as exc:
        sys.exit(f"Сборка остановлена — {exc}")
