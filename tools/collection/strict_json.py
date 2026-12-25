"""Strict JSON for experiment inputs and submitted data."""
import json
import math


def parse_json(text, source="JSON"):
    """Reject ambiguous objects and non-finite numbers, including nested evidence."""
    def unique(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise ValueError(f"{source}: повтор ключа")
        return obj

    def check(value, field):
        if isinstance(value, dict):
            for name, child in value.items():
                check(child, name)
        elif isinstance(value, list):
            for child in value:
                check(child, field)
        elif type(value) is float and not math.isfinite(value):
            raise ValueError(f"В поле {field} требуется конечное число")

    data = json.loads(text, object_pairs_hook=unique)
    check(data, "JSON")
    return data


def read(path):
    return parse_json(path.read_text(encoding="utf-8"), source=path.name)


def read_answer(work, path):
    """Read a bounded submission stored outside the participant checkout."""
    if (path is None or path.is_symlink() or not path.is_file()
            or path.resolve().is_relative_to(work.resolve()) or path.stat().st_size > 65536):
        raise ValueError("Для --answer нужен обычный файл JSON до 64 КиБ вне рабочей копии")
    try:
        return read(path)
    except RecursionError as exc:
        raise ValueError("Слишком глубокая вложенность ответа") from exc
