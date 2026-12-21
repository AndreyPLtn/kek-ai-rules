"""Offline project source registry. Only an explicit probe reads sample data."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tomllib

DEFAULT = Path(".agents/sources.toml")
IDENT = re.compile(r"[a-z][a-z0-9_-]*")
VIA = re.compile(r"(mcp|plugin|cli|api):([A-Za-z0-9_][A-Za-z0-9_.-]*)")
KINDS = {
    "issue": "read search comments history links",
    "document": "read search sections history diff",
    "code": "read search history diff blame",
    "review": "read threads changes status",
    "design": "read components variables preview",
    "ci": "read runs status logs artifacts",
    "observability": "read logs metrics traces",
    "api": "read search history diff",
    "communication": "read search threads",
    "data": "read schema search",
}
FIELDS = {"kind", "area", "provider", "via", "container", "path", "authority",
          "related_source", "operations"}
STATES = {"available", "partial", "unavailable", "unauthorized", "unsupported",
          "ambiguous", "stale", "not_found"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def identifier(value):
    return isinstance(value, str) and IDENT.fullmatch(value)


def label(value):
    return isinstance(value, str) and value.strip() == value and value and value.isprintable()


def local_path(file, raw):
    require(label(raw) and not Path(raw).is_absolute(), "Нужен относительный path")
    base = file.parent.resolve()
    root = base.parent if base.name == ".agents" else base
    target = (base / raw).resolve()
    require(target.is_relative_to(root), "Путь за пределами проекта")
    return target


def load(file):
    require(not file.is_symlink(), "Ожидается локальный файл реестра без ссылки")
    if file.parent.name == ".agents":
        require(not file.parent.is_symlink(), "Ожидается локальный каталог .agents")
    try:
        config = tomllib.loads(file.read_text(encoding="utf-8"))
    except (UnicodeError, tomllib.TOMLDecodeError):
        raise ValueError("Проверьте синтаксис TOML и кодировку UTF-8") from None
    entries = config.get("sources")
    require(set(config) == {"sources"} and isinstance(entries, dict) and entries,
            "Нужны только секции [sources.<alias>]")
    owners = {}
    for alias, item in entries.items():
        require(identifier(alias) and isinstance(item, dict), "Проверьте имя и таблицу источника")
        require(set(item) <= FIELDS, f"{alias}: недопустимое поле. Не храните секреты и команды")
        for field in ("kind", "area", "provider"):
            require(identifier(item.get(field)), f"{alias}: проверьте {field}")
        kind = item["kind"]
        require(kind in KINDS, f"{alias}: неизвестный kind")
        via = item.get("via")
        if via == "local":
            require("container" not in item, f"{alias}: для local нужен только path")
            local_path(file, item.get("path"))
        else:
            require(label(via) and VIA.fullmatch(via), f"{alias}: проверьте via")
            name = item.get("container")
            require("path" not in item and label(name) and not any(c in name for c in ":?@&="),
                    f"{alias}: нужен container без URL и параметров подключения")
        for attr in ("authority", "operations"):
            values = item.get(attr, [])
            require(isinstance(values, list) and all(identifier(v) for v in values)
                    and len(values) == len(set(values)), f"{alias}: проверьте {attr}")
        require(set(item.get("operations", [])) <= set(KINDS[kind].split()),
                f"{alias}: операция не соответствует типу ресурса")
        for claim in item.get("authority", []):
            key = item["area"], claim
            prev = owners.setdefault(key, alias)
            require(prev == alias, f"{alias} и {prev}: конфликт владельцев {claim} в {key[0]}")
    for alias, item in entries.items():
        if "related_source" in item:
            other = item["related_source"]
            require(item["kind"] == "review" and identifier(other)
                    and entries.get(other, {}).get("kind") == "code",
                    f"{alias}: related_source должен связывать review с существующим code")
    return entries


def choose(entries, alias=None, *, kind=None, area=None, authority=None, operation=None, probe_read=False):
    """Check identity before capability. Never reroute a denied or unavailable request."""
    matches = [(key, entry) for key, entry in entries.items()
               if (alias is None or alias == key)
               and (kind is None or kind == entry["kind"])
               and (area is None or area == entry["area"])
               and (authority is None or authority in entry.get("authority", []))]
    require(matches, "unmapped — нет соответствующего источника")
    require(len(matches) == 1, "ambiguous — уточните источник или область")
    name, item = matches[0]
    if probe_read:
        operation = "read"
    if operation is not None:
        require(operation in KINDS[item["kind"]].split(),
                f"{name}: unsupported — операция неприменима к типу источника")
        if "operations" in item:
            require(operation in item["operations"],
                    f"{name}: unsupported — операция отсутствует в описании")
        else:
            require(probe_read, f"{name}: unknown — список операций не задан")
    return name, item


def doctor(file, item):
    via = item["via"]
    if via == "local":
        return "present" if local_path(file, item["path"]).exists() else "missing"
    if via.startswith("cli:"):
        return "on_path" if shutil.which(via.split(":", 1)[1]) else "missing"
    return "check_in_client"


def probe(file, alias, item, resource, reader=None):
    """Read one bounded local sample or ask an operator-selected trusted adapter."""
    require(label(resource), "Укажите проверяемый ресурс")
    if item["via"] == "local":
        require(not reader, "Для локального пути внешний адаптер не нужен")
        root = local_path(file, item["path"])
        require(not Path(resource).is_absolute(), "Нужен относительный путь к образцу")
        target = (root / resource).resolve()
        require(target.is_relative_to(root), "Образец за пределами источника")
        try:
            if not target.is_file():
                return "not_found"
            with target.open("rb") as stream:
                stream.read(1)
            return "available"
        except PermissionError:
            return "unauthorized"
    if not reader:
        return "unsupported"
    require(Path(reader).is_absolute() and Path(reader).is_file() and os.access(reader, os.X_OK),
            "Нужен абсолютный путь к доверенному исполняемому адаптеру")
    request = dict(source=alias, operation="read", resource=resource,
                   **{k: item[k] for k in ("via", "provider", "kind", "container")})
    try:
        result = subprocess.run([reader], input=json.dumps(request).encode(), capture_output=True,
                                timeout=15, check=True)
        reply = json.loads(result.stdout)
    except (OSError, ValueError, subprocess.SubprocessError):
        return "unavailable"
    if (not isinstance(reply, dict) or reply.get("source") != alias
            or reply.get("resource") != resource or not isinstance(reply.get("status"), str)
            or reply["status"] not in STATES):
        return "unavailable"
    return reply["status"]


def main():
    parser = argparse.ArgumentParser(description="Карта источников проекта")
    parser.add_argument("action", choices=["list", "check", "select", "doctor", "probe"])
    parser.add_argument("--config", type=Path, default=os.getenv("SOURCES") or None)
    parser.add_argument("--source", default=os.getenv("SOURCE") or None)
    parser.add_argument("--kind", choices=KINDS)
    parser.add_argument("--area")
    parser.add_argument("--authority")
    parser.add_argument("--operation")
    parser.add_argument("--resource", default=os.getenv("RESOURCE") or None)
    parser.add_argument("--reader")
    args = parser.parse_args()
    file = args.config or DEFAULT
    action = args.action
    if action not in ("select", "probe") and any(arg is not None for arg in
                                                (args.kind, args.area, args.authority, args.operation)):
        parser.error("Фильтры ресурса доступны для select и probe")
    if action != "probe" and args.reader is not None:
        parser.error("Внешний адаптер применяется только для probe")
    if not args.config and not file.exists() and not file.is_symlink():
        require(action not in ("select", "probe") and not args.source, "unmapped — нет реестра")
        print(json.dumps({"registry": "absent", "sources": {}}))
        return 0
    entries = load(file)
    if action in ("select", "probe"):
        if action == "probe":
            require(args.source, "Укажите один источник через --source или SOURCE")
            require(args.operation in (None, "read"), "unsupported — probe проверяет только read")
        name, item = choose(entries, args.source, kind=args.kind, area=args.area,
                            authority=args.authority, operation=args.operation, probe_read=action == "probe")
        if action == "probe":
            status = probe(file, name, item, args.resource, args.reader)
            print(json.dumps(dict(source=name, status=status)))
            return 0 if status == "available" else 1
        out = {name: item}
    elif action == "check":
        out = {"registry": "valid", "count": len(entries)}
    else:
        if args.source:
            entries = dict([choose(entries, args.source)])
        if action == "doctor":
            out = {name: doctor(file, item) for name, item in entries.items()}
        else:
            out = entries
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return int(action == "doctor" and "missing" in out.values())


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, RuntimeError, ValueError) as exc:
        sys.exit(f"Проверка источников прервана — {exc}")
