"""Compare a clean build with the working tree and the last synchronized snapshot."""
import difflib
import hashlib
import json
import os
import shutil
import tempfile
from collections import Counter
from pathlib import Path

import assemble
from paths import MANIFEST, PROFILES, STORES, profile_dirs
import recipes


def fingerprint(path):
    if path.is_symlink():
        return "link:" + os.readlink(path)
    if path.is_file():
        mode = "executable:" if path.stat().st_mode & 0o111 else "sha256:"
        return mode + hashlib.sha256(path.read_bytes()).hexdigest()
    if path.exists():
        raise ValueError(f"{path}: ожидался обычный файл или ссылка")
    return None


def snapshot(root):
    """Keep package keys relative to profiles/ and independent of the export directory."""
    entries = {}
    for folder in profile_dirs(root / PROFILES):
        for path in folder.rglob("*"):
            if path.is_symlink() or not path.is_dir():
                entries[path.relative_to(root / PROFILES).as_posix()] = fingerprint(path)
    return entries


def columns(text, kind):
    return {f"{STORES}/{kind}/README.md#{m[2]}": m[3] for line in text.splitlines()
            if (m := recipes.ROW.fullmatch(line))}


def load_manifest(lock):
    previous = json.loads(recipes.read(lock))
    if not isinstance(previous, dict) or not all(isinstance(v, str) for v in previous.values()):
        raise ValueError(f"{MANIFEST}: неверный снимок")
    # Compare against the last synchronized columns even on the first sync after the move.
    for key in list(previous):
        if key.startswith(("skills-store/README.md#", "roles-store/README.md#")):
            current = f"{STORES}/" + key.replace("-store/", "/", 1)
            if current in previous:
                raise ValueError(f"{MANIFEST}: повтор записи {current}")
            previous[current] = previous.pop(key)
    return previous


def encode(entries):
    return json.dumps(entries, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def audit(entries, specs):
    print("Состав сборки и проверка повторов")
    for spec in specs.values():
        values = [v for k, v in entries.items() if k.startswith(spec["output"] + "/")]
        links = sum(v.startswith("link:") for v in values)
        print(f'{spec["output"]} — файлов {len(values)-links}, ссылок {links}, '
              f'ролей {len(spec["roles"])}, навыков {len(spec["skills"])}')
    by_path = Counter(k.split("/", 1)[1] for k in entries if "/" in k and "#" not in k)
    variants = Counter((k.split("/", 1)[1], v) for k, v in entries.items() if "#" not in k)
    groups = {path for (path, _), n in variants.items() if n > 1}
    print(f"Пути с одинаковыми копиями в нескольких профилях — {len(groups)}.")
    print("Пути с вариантами по рецептам")
    for path in sorted(by_path):
        counts = [n for (name, _), n in variants.items() if name == path]
        if len(counts) > 1:
            print(f"  {path} — вариантов {len(counts)} в {by_path[path]} профилях")


def publish(root, pending):
    # All conflicts are checked before the first replacement. Preserve unchanged files and mtimes.
    for rel, (_, before) in pending.items():
        dest = root / rel
        if fingerprint(dest) != before or dest.parent.resolve() != dest.parent:
            raise ValueError(f"{rel}: путь изменился во время сборки")
    for rel, (source, before) in pending.items():
        dest = root / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.parent.resolve() != dest.parent or fingerprint(dest) != before:
            raise ValueError(f"{rel}: конфликт перед заменой")
        with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
            new = Path(tmp) / "new"
            shutil.copyfile(source, new, follow_symlinks=False)
            new.replace(dest)


def run(root, action):
    specs = assemble.validate_sources(root)
    lock = root / MANIFEST
    lock_before = fingerprint(lock)
    previous = load_manifest(lock)
    with tempfile.TemporaryDirectory() as tmp:
        stage = Path(tmp)
        (stage / PROFILES).mkdir()
        assemble.build_all(root, specs, stage / PROFILES)
        actual, expected = snapshot(root), snapshot(stage)
        if action == "audit":
            audit(expected, specs)
        pending = {}
        for kind in ("skills", "roles"):
            rel = f"{STORES}/{kind}/README.md"
            path = root / rel
            original = fingerprint(path)
            before = path.read_text()
            after = recipes.catalog_text(root, kind, specs)
            actual.update(columns(before, kind))
            expected.update(columns(after, kind))
            if before != after:
                target = stage / rel
                target.parent.mkdir(parents=True)
                target.write_text(after)
                pending[rel] = target, original
        errors, conflicts = [], []
        for key in sorted(actual.keys() | expected.keys()):
            old, new = actual.get(key), expected.get(key)
            if old == new:
                continue
            column = key.startswith(f"{STORES}/")
            rel = key if column else f"{PROFILES}/{key}"
            reason = "лишний путь" if new is None else "отсутствует" if old is None else "расхождение"
            errors.append(f"{rel}: {reason}")
            if action == "diff" and column:
                print(f"{rel} — {old} → {new}")
            if action == "diff" and not column and old and new and old.startswith("sha256:") and new.startswith("sha256:"):
                print("".join(difflib.unified_diff(
                    (root / rel).read_text(errors="replace").splitlines(True),
                    (stage / rel).read_text(errors="replace").splitlines(True),
                    fromfile=rel, tofile="build/" + rel, n=2)), end="")
            if new is None or (old != previous.get(key) and not (old == "—" and key not in previous)):
                conflicts.append(f"{rel}: {reason}, сохраните локальные изменения и согласуйте с источником")
            elif not column:
                pending[rel] = stage / rel, old
        if lock.read_text() != encode(expected):
            errors.append(f"{MANIFEST}: требуется make ai-sync")
            (stage / MANIFEST).parent.mkdir(parents=True)
            (stage / MANIFEST).write_text(encode(expected))
            pending[str(MANIFEST)] = stage / MANIFEST, lock_before
        if action != "sync":
            return errors
        if conflicts:
            return conflicts
        publish(root, pending)
        print(f"Обновлено файлов и ссылок — {len(pending)}.")
        return []
