#!/usr/bin/env python3
"""Check bundle links, discovery metadata and adapter consistency with Python 3.11+."""

from __future__ import annotations

import argparse
import os
import re
import sys
import tomllib
from pathlib import Path
from urllib.parse import unquote, urlsplit


def frontmatter(text: str) -> str | None:
    match = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)", text, re.S)
    return match.group(1) if match else None


def discovery_fields(text: str) -> dict[str, str]:
    """Read required discovery fields; this is deliberately not a full YAML parser."""
    header = frontmatter(text)
    if header is None:
        return {}
    return {
        key: value.strip().strip("\"'")
        for key, value in re.findall(r"^(name|description):[ \t]*(.+)$", header, re.M)
    }


def prose(text: str) -> str:
    result = []
    fence = None
    for line in text.splitlines():
        match = re.match(r"^\s*(`{3,}|~{3,})(.*)$", line)
        if match:
            marker, suffix = match.groups()
            if fence is None:
                fence = marker
            elif marker[0] == fence[0] and len(marker) >= len(fence) and not suffix.strip():
                fence = None
            continue
        if fence is None:
            result.append(line)
    return "\n".join(result)


def anchors(text: str) -> set[str]:
    result: set[str] = set()
    counts: dict[str, int] = {}
    for line in prose(text).splitlines():
        match = re.match(r"^#{1,6}\s+(.+?)\s*#*\s*$", line)
        if not match:
            continue
        slug = re.sub(r"[^\w\- ]", "", match.group(1).lower()).replace(" ", "-")
        count = counts.get(slug, 0)
        result.add(f"{slug}-{count}" if count else slug)
        counts[slug] = count + 1
    return result


def check(root: Path) -> list[str]:
    root = root.resolve()
    errors: list[str] = []

    def error(path: Path, message: str) -> None:
        errors.append(f"{path.relative_to(root)}: {message}")

    def walk(path: Path, ancestors: frozenset[Path] = frozenset()):
        if path.is_symlink():
            if path.readlink().is_absolute():
                error(path, "use a relative symlink for relocation")
            try:
                resolved = path.resolve(strict=True)
            except (OSError, RuntimeError):
                error(path, "broken or cyclic symlink")
                return
            if not resolved.is_relative_to(root):
                error(path, "symlink leaves the project root")
                return
        if path.is_dir():
            resolved = path.resolve()
            if resolved in ancestors:
                error(path, "directory link cycle")
                return
            for child in sorted(path.iterdir()):
                yield from walk(child, ancestors | {resolved})
        elif path.is_file():
            yield path

    files = []
    directories = {".agents", ".claude", ".codex", "skills", "agents_docs", "scripts"}
    for entry in ("AGENTS.md", "CLAUDE.md", "AGENTS_README.md", *sorted(directories)):
        path = root / entry
        if not path.exists():
            error(path, "required entry is missing")
        elif entry in directories and not path.is_dir():
            error(path, "required directory is not a directory")
        elif entry not in directories and not path.is_file():
            error(path, "required file is not a file")
        else:
            files.extend(walk(path))
    if errors:
        return errors

    for path in files:
        if path.suffix != ".md":
            continue
        text = prose(path.read_text(encoding="utf-8"))
        for match in re.finditer(r"\[[^\]\n]+\]\(([^)\n]+)\)", text):
            destination = match.group(1).strip()
            if destination.startswith("<"):
                destination = destination[1:].split(">", 1)[0]
            else:
                destination = destination.split(maxsplit=1)[0]
            url = urlsplit(destination)
            if url.scheme or url.netloc:
                continue
            # Markdown URLs resolve '..' lexically before filesystem symlinks are followed.
            target = Path(os.path.normpath(path.parent / unquote(url.path))) if url.path else path
            resolved = target.resolve()
            if not resolved.is_relative_to(root):
                error(path, f"local link leaves the project root: {destination}")
            elif not target.exists():
                error(path, f"missing local link: {destination}")
            elif url.fragment and target.suffix == ".md":
                if unquote(url.fragment) not in anchors(target.read_text(encoding="utf-8")):
                    error(path, f"missing heading: {destination}")

    skills = [path for path in sorted((root / "skills").iterdir()) if path.is_dir()]
    if not skills:
        error(root / "skills", "no canonical skills found")
    for skill in skills:
        entry = skill / "SKILL.md"
        if not entry.is_file():
            error(entry, "missing skill entrypoint")
            continue
        fields = discovery_fields(entry.read_text(encoding="utf-8"))
        if fields.get("name") != skill.name or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", skill.name):
            error(entry, "skill name must match its hyphen-case directory")
        if not fields.get("description", "").strip():
            error(entry, "missing discovery description")
        expected = {p.relative_to(skill): p.read_bytes() for p in walk(skill)}
        for client in (".agents", ".claude"):
            alias = root / client / "skills" / skill.name
            if not alias.is_dir():
                error(alias, "missing discovery directory")
                continue
            actual = {p.relative_to(alias): p.read_bytes() for p in walk(alias)}
            if actual != expected:
                error(alias, "discovery copy differs from canonical skill")

    roles = sorted((root / ".agents" / "roles").glob("*.md"))
    if not roles:
        error(root / ".agents" / "roles", "no canonical roles found")
    for role in roles:
        fields = discovery_fields(role.read_text(encoding="utf-8"))
        if fields.get("name") != role.stem or not fields.get("description"):
            error(role, "role requires a matching name and description")
        alias = root / ".claude" / "agents" / role.name
        if not alias.is_file() or alias.read_bytes() != role.read_bytes():
            error(alias, "Claude role must match the canonical role")
        adapter = root / ".codex" / "agents" / f"{role.stem}.toml"
        if not adapter.is_file():
            error(adapter, "missing Codex role adapter")
            continue
        try:
            config = tomllib.loads(adapter.read_text(encoding="utf-8"))
        except tomllib.TOMLDecodeError as exc:
            error(adapter, f"invalid TOML: {exc}")
            continue
        route = f".agents/roles/{role.name}"
        description = config.get("description")
        instructions = config.get("developer_instructions")
        if (config.get("name") != role.stem
                or not isinstance(description, str) or not description.strip()
                or not isinstance(instructions, str) or route not in instructions):
            error(adapter, "adapter must name and route to its canonical role")

    config_path = root / ".codex" / "config.toml"
    try:
        tomllib.loads(config_path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as exc:
        error(config_path, f"unreadable or invalid TOML: {exc}")
    if "@AGENTS.md" not in (root / "CLAUDE.md").read_text(encoding="utf-8").splitlines():
        error(root / "CLAUDE.md", "missing shared AGENTS.md import")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()
    errors = check(args.root)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("Bundle links, discovery fields and role adapters: OK")
    print("Static check only; client discovery, full YAML/schema validation and agent behavior are not tested.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
