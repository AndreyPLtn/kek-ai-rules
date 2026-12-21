"""Profile recipes, ordered triggers and generated catalog columns."""
import re
import tomllib

NAME = r"[a-z0-9]+(?:-[a-z0-9]+)*"
PATH = rf"(?:{NAME}/)*{NAME}\.md"
SLOTS = {"links", "guide", "setup", "workflow", "terms", "rows"}
LISTS = {"skills", "roles", "rules", "docs", "matrix", "evals"}
REQUIRED = LISTS | {"title", "purpose", "difference", "number", "threads", "workflow"}
COMMON_EVALS = {"observation", "environment", "evidence", "refactoring", "traces", "review", "iteration", "report-guidance"}
ROW = re.compile(rf"(\| \[({NAME})\]\(\2/README\.md\) \| [^|]+ \| )([^|]+)( \|)")


def read(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"{path}: нужен локальный файл")
    text = path.read_text()
    if not text.strip():
        raise ValueError(f"{path}: пустой источник")
    return text


def load(root):
    store = root / "profiles-store"
    if store.is_symlink():
        raise ValueError(f"{store}: нужен локальный каталог")
    result = {}
    for folder in sorted(store.iterdir()):
        if not folder.is_dir():
            continue
        if folder.is_symlink() or not re.fullmatch(NAME, folder.name):
            raise ValueError(f"{folder}: неверный путь профиля")
        path = folder / "profile.toml"
        spec = tomllib.loads(read(path))
        fields = spec.keys() - {"fragments", "route_suffix", "capacity"}
        if fields != REQUIRED:
            raise ValueError(f"{path}: проверьте поля {sorted(fields ^ REQUIRED)}")
        for key in ("number", "threads"):
            if type(spec[key]) is not int or spec[key] <= 0:
                raise ValueError(f"{path}: проверьте {key}")
        for key in ("title", "purpose", "difference"):
            value = spec[key]
            if not isinstance(value, str) or not value.strip() or re.search(r"[|\r\n]", value):
                raise ValueError(f"{path}: проверьте {key}")
        for key in LISTS:
            items = spec[key]
            pattern = PATH if key in ("rules", "docs") else NAME
            if (not isinstance(items, list) or any(not isinstance(x, str) or not re.fullmatch(pattern, x)
                                                  for x in items) or len(set(items)) != len(items)):
                raise ValueError(f"{path}: неверные значения или повтор в {key}")
        if (spec["workflow"] not in ("core", "standard") or spec.get("capacity", "default") not in
                ("default", "team") or not spec["skills"] or not spec["roles"]):
            raise ValueError(f"{path}: проверьте workflow, capacity, skills и roles")
        for key, allowed in (("fragments", SLOTS), ("route_suffix", spec["skills"])):
            opts = spec.setdefault(key, {})
            if (not isinstance(opts, dict) or set(opts) - set(allowed)
                    or any(not isinstance(x, str) or not re.fullmatch(NAME if key == "fragments"
                                                                      else r"[^|\r\n]+", x)
                           for x in opts.values())):
                raise ValueError(f"{path}: проверьте {key}")
        if (not COMMON_EVALS.issubset(spec["evals"]) or spec["matrix"][:1] != ["intro"]
                or "review" not in spec["matrix"]):
            raise ValueError(f"{path}: неполный набор обязательных проверок")
        n = spec["number"]
        if n in result:
            raise ValueError(f"{path}: повтор номера профиля {n}")
        spec.update(slug=folder.name, output=f"{n}-agent-rules-{folder.name}")
        result[n] = spec
    if not result:
        raise ValueError(f"{store}: профили отсутствуют")
    return dict(sorted(result.items()))


def triggers(root, spec):
    tasks = tomllib.loads(read(root / "skills-store/routes.toml"))
    rows = {}
    for name in spec["skills"]:
        value = tasks.get(name)
        if not isinstance(value, str) or not value.strip() or re.search(r"[\r\n|]", value):
            raise ValueError(f"skills-store/routes.toml: проверьте условие {name}")
        rows[name] = value + spec["route_suffix"].get(name, "")
    return rows


def membership(specs, kind):
    result = {}
    for number, spec in specs.items():
        for name in spec[kind]:
            result.setdefault(name, set()).add(number)
    return result


def catalog_text(root, kind, specs):
    """Preserve the descriptions. Only the membership column is generated."""
    folder = root / (kind + "-store")
    if folder.is_symlink():
        raise ValueError(f"{folder}: нужен локальный каталог")
    members = membership(specs, kind)
    actual = {p.name for p in folder.iterdir() if p.is_dir() and not p.name.startswith((".", "__"))}
    if set(members) != actual:
        raise ValueError(f"{folder}: проверьте состав {sorted(set(members) ^ actual)}")
    if kind == "skills":
        routes = tomllib.loads(read(folder / "routes.toml"))
        if set(routes) != actual:
            raise ValueError(f"{folder}: проверьте условия {sorted(set(routes) ^ actual)}")
    lines = read(folder / "README.md").splitlines(keepends=True)
    seen = set()
    for i, line in enumerate(lines):
        if not line.startswith("| ["):
            continue
        match = ROW.fullmatch(line.rstrip("\n"))
        if not match or match[2] not in actual or match[2] in seen:
            raise ValueError(f"{folder}/README.md: неверная строка {line}")
        name = match[2]
        seen.add(name)
        ids = sorted(members[name])
        cell = ", ".join(map(str, ids))
        if kind == "skills" and len(ids) == 1:
            cell += " · " + specs[ids[0]]["slug"].capitalize()
        if kind == "skills" and len(ids) >= 3 and ids == list(range(ids[0], ids[-1] + 1)):
            cell = f"{ids[0]}–{ids[-1]}"
        lines[i] = match[1] + cell + match[4] + "\n"
    if seen != actual:
        raise ValueError(f"{folder}/README.md: нет строк {sorted(actual - seen)}")
    return "".join(lines)
