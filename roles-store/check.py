"""Verify role consumers from any working directory."""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".agents/tools/collection"))

from catalog import verify

if __name__ == "__main__":
    try:
        problems = verify(ROOT, ("roles",))
    except (ValueError, RuntimeError, OSError) as exc:
        sys.exit(str(exc))
    if problems:
        sys.exit("\n".join(problems))
    print("Состав, тексты ролей и адаптеры совпадают с каталогом.")
