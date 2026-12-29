"""Collection layout. Keep paths relative to support isolated builds and checks."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STORES = Path("stores")
PROFILES = Path("profiles")
REFERENCE = Path("reference")
COLLECTION = Path("tools/collection")
STORE_NAMES = ("recipes", "rules", "docs", "evals", "roles", "skills", "integrations")
MANIFEST = STORES / "recipes/manifest.json"
INVENTORY = REFERENCE / "inventory.generated.md"
PROFILE_README = Path("README.md")
PROFILE_DOCS = Path("docs")
PROFILE_EVALS = PROFILE_DOCS / "evals.md"
ARCHIVED_EVALS = Path("dev_doc/evals.md")


def archived_guide(source, link):
    """Return a current counterpart only for references predating the docs move."""
    article = source.parent == REFERENCE / "sources" and re.match(r"^(\d+)-", source.name)
    entry = source.parent == REFERENCE / "template-updates" and re.match(r"^(\d{4}-\d{2}-\d{2})-", source.name)
    if not ((article and int(article[1]) <= 31) or (entry and entry[1] < "2026-12-29")):
        return None
    match = re.fullmatch(r"\.\./\.\./profiles/(\d+-agent-rules-[\w-]+)/((?:[\w-]+/)*[\w-]+\.md)(?:#(.*))?", link)
    if not match:
        return None
    profile, old, anchor = match.groups()
    if old == "AGENTS_README.md":
        return PROFILES / profile / PROFILE_README
    if not old.startswith("dev_doc/"):
        return None
    page = old.removeprefix("dev_doc/")
    if profile == "3-agent-rules-orchestration-lab":
        if page == "README.md" and anchor == "локальные-счётчики":
            page = "orchestration/counters.md"
        elif page == "orchestration-analysis.md":
            page = "orchestration/analysis.md"
        elif page == "examples/local-pilot.md":
            page = "orchestration/examples/local-pilot.md"
    return PROFILES / profile / PROFILE_DOCS / page


def evaluation_path(profile):
    """Keep archived profiles usable without exposing a second set of answers."""
    matches = [rel for rel in (PROFILE_EVALS, ARCHIVED_EVALS) if (profile / rel).is_file()]
    if len(matches) != 1:
        raise ValueError(f"{profile}: нужен ровно один файл сценариев оценки")
    return matches[0]


def local_dir(path):
    if path.is_symlink() or not path.is_dir():
        raise ValueError(f"{path}: нужен локальный каталог")
    return path


def store(root, kind):
    return local_dir(local_dir(root / STORES) / kind)


def profile_dirs(base):
    for folder in sorted(local_dir(base).glob("[1-9]*-agent-rules-*")):
        yield local_dir(folder)
