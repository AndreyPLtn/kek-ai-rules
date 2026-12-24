"""Offline review of portable content. Never print matched text or private terms."""
import argparse
import os
from pathlib import Path
import re
import sys
import unicodedata
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
ADDRESS = re.compile(
    r"\b[a-z][a-z0-9+.-]*://|(?<!:)//(?=[\w-]+\.)|\bmailto:(?=\w)|"
    r"\bgit@[\w.-]+:|\b(?:\d{1,3}\.){3}\d{1,3}\b|"
    r"\b[\w.+-]+@[\w.-]+\.\w+|\b(?:[\w-]+\.)+(?:com|org|net|ru|рф|io|dev|ai|"
    r"cloud|app|team|corp|internal|local|su|co|tech|company|biz|info|edu|gov)\b", re.I)
PERSONAL = re.compile(r"/(?:home|Users)/[^/\s]+|[a-z]:[\\/]Users[\\/]", re.I)
IDENTIFIER = re.compile(r"\b[A-Z][A-Z_][_0-9A-Z]*-\d+\b")
PACKAGE = re.compile(r"(?<!\w)@[\w.-]+/[\w.-]+")
REVISION = re.compile(r"\b[0-9a-f]{40}\b", re.I)
NAME = re.compile(
    r"\b(?i:проект(?:[аеу]|ом)?|организаци(?:[яию]|ей)|компани(?:[яию]|ей)|"
    r"репозитори[йя]|заказчик|project|organization|company|customer|repository|ООО|ПАО|АО)"
    r"\s*[:=]?\s+[«\"`]?[A-ZА-ЯЁ][\w-]{2,}|\b[A-Z][\w-]+\s+(?:Inc|Corp|LLC|Ltd|GmbH)\b")

# Reserved examples, technical notation and identifiers exercised by local fixtures.
KNOWN_KEYS = {"SHA-256", "UTF-8", "AB-104", "CR-1", "CR-2", "WEB-42", "PARTNER-7",
              "PAY-1", "PAY-42", "TEAM-4", "TEAM-42"}
EXAMPLE = re.compile(r"\b(?:[\w.+-]+@)?(?:[\w-]+\.)*example\.(?:org|invalid)\b(?!\.\w)", re.I)
HOST_PARAM = re.compile(r"https[:]//(?:\{(?:self\.)?host\}|example\.invalid\b)", re.I)


def normalize(text):
    return unicodedata.normalize("NFKC", unquote(text))


def private_terms(root, filename):
    if not filename:
        return ()
    try:
        path = Path(filename).resolve(strict=True)
        if path.is_relative_to(root) or not path.is_file():
            raise ValueError
        terms = tuple(normalize(row.strip()).casefold()
                      for row in path.read_text(encoding="utf-8").splitlines() if row.strip())
        if not terms:
            raise ValueError
        return terms
    except (ValueError, OSError, RuntimeError):
        raise ValueError("Нужен непустой файл NEUTRALITY_TERMS_FILE в UTF-8 вне коллекции") from None


def issue(text, terms, *, python=False):
    text = normalize(text)
    if terms:
        folded = text.casefold()
        if any(word in folded for word in terms):
            return "совпадение с локальным списком"
    if python:
        # Runtime URLs use a host supplied by the caller. Test inputs use reserved domains.
        text = HOST_PARAM.sub("", text)
    if ADDRESS.search(EXAMPLE.sub("", text)):
        return "внешний адрес"
    if PERSONAL.search(text):
        return "путь пользователя"
    if NAME.search(text):
        return "возможное имя проекта или организации"
    if any(key not in KNOWN_KEYS for key in IDENTIFIER.findall(text)):
        return "похожий на реальный ключ задачи"
    if any(not name.startswith("@sample/") for name in PACKAGE.findall(text)):
        return "имя пакета с владельцем"
    if REVISION.search(text.replace("0123456789abcdef0123456789abcdef01234567", "")):
        return "внешняя ревизия"
    return None


def scan(root, terms=(), *, stores_only=False):
    def report_error(error):
        raise error

    if stores_only:
        stores = root / "stores"
        if stores.is_symlink() or not stores.is_dir() or not any(stores.iterdir()):
            raise ValueError("Для проверки исходников нужен непустой локальный каталог stores/")

    for folder, dirs, files in os.walk(root, onerror=report_error):
        base = Path(folder)
        if base == root and stores_only:
            dirs[:] = [stores.name]
            files = []
        dirs[:] = sorted(d for d in dirs if d not in (".git", "__pycache__"))
        for name in sorted(dirs + files):
            path = base / name
            rel = path.relative_to(root).as_posix()
            if reason := issue(rel, terms):
                parent = base.relative_to(root).as_posix()
                safe = "…" if issue(parent, terms) else parent
                yield f"{safe}/… — {reason} в пути"
                continue
            if path.is_symlink():
                target = os.readlink(path)
                if (Path(target).is_absolute() or not path.resolve().is_relative_to(root)
                        or issue(target, terms)):
                    yield f"{rel} — проверьте цель ссылки"
                continue
            if name in dirs or path.suffix in (".pyc", ".pyo"):
                continue
            if not path.is_file():
                yield f"{rel} — проверьте тип файла"
                continue
            try:
                data = path.read_text(encoding="utf-8")
                if "\0" in data:
                    raise ValueError
            except ValueError:
                yield f"{rel} — требуется ручная проверка содержимого"
                continue
            for number, line in enumerate(data.splitlines(), 1):
                if reason := issue(line, terms, python=path.suffix == ".py"):
                    yield f"{rel}:{number} — {reason}"


def main():
    parser = argparse.ArgumentParser(description="Проверка нейтральности коллекции")
    parser.add_argument("--stores", action="store_true")
    args = parser.parse_args()
    try:
        terms = private_terms(ROOT, os.environ.get("NEUTRALITY_TERMS_FILE"))
        errors = list(scan(ROOT, terms, stores_only=args.stores))
    except ValueError as exc:
        sys.exit(str(exc))
    except (OSError, RuntimeError):
        sys.exit("Не удалось прочитать все файлы и ссылки")
    if errors:
        sys.exit("\n".join(errors))
    print("Проверка нейтральности пройдена. Локальный список " +
          ("использован." if terms else "не задан."))


if __name__ == "__main__":
    main()
