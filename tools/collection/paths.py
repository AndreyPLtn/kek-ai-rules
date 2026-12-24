"""Collection layout. Keep paths relative to support isolated builds and checks."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STORES = Path("stores")
PROFILES = Path("profiles")
REFERENCE = Path("reference")
COLLECTION = Path("tools/collection")
STORE_NAMES = ("recipes", "rules", "docs", "evals", "roles", "skills", "integrations")
MANIFEST = STORES / "recipes/manifest.json"
INVENTORY = REFERENCE / "inventory.generated.md"


def local_dir(path):
    if path.is_symlink() or not path.is_dir():
        raise ValueError(f"{path}: нужен локальный каталог")
    return path


def store(root, kind):
    return local_dir(local_dir(root / STORES) / kind)


def profile_dirs(base):
    for folder in sorted(local_dir(base).glob("[1-9]*-agent-rules-*")):
        yield local_dir(folder)
