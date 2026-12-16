"""Read aggregate counts from an explicitly selected local Codex database."""
import argparse
import json
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta
from pathlib import Path


def summarize(db, root, start, end):
    rows = db.execute("""
        WITH RECURSIVE tree(id, depth_group) AS (
          SELECT id, 0 FROM threads t
          WHERE cwd = ? AND created_at >= ? AND created_at < ?
          AND NOT EXISTS (SELECT 1 FROM thread_spawn_edges WHERE child_thread_id = t.id)
          UNION
          SELECT child_thread_id, 1 FROM thread_spawn_edges JOIN tree ON parent_thread_id = id
        )
        SELECT depth_group, count(*), count(tokens_used), sum(tokens_used)
        FROM tree LEFT JOIN threads USING (id) GROUP BY depth_group
    """, (str(root.resolve()), start.timestamp(), end.timestamp()))
    counts = {group: (n, known, total) for group, n, known, total in rows}
    main, known, tokens = counts.get(0, (0, 0, 0))
    if main != known:
        tokens = None
    children, measured, partial = counts.get(1, (0, 0, 0))
    delegated = partial if measured == children else None
    return dict(start=start.isoformat(), end=end.isoformat(), chats=main, descendants=children,
                measured_descendants=measured, missing_descendants=children - measured,
                known_child_tokens=partial, main_tokens=tokens, child_tokens=delegated,
                child_to_main=delegated / tokens if tokens and delegated is not None else None)


def periods(path, root, end):
    if not root.is_dir() or not path.is_file():
        raise ValueError("Проверьте путь к базе и рабочему каталогу")
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        return [summarize(db, root, end - timedelta(days=i+7), end - timedelta(days=i)) for i in (7, 0)]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Сравнить две недели по дате начала диалогов")
    parser.add_argument("--db", type=Path, required=True)
    parser.add_argument("--root", type=Path, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(periods(args.db, args.root, datetime.now().astimezone()), indent=2))
    except (OSError, sqlite3.Error, ValueError) as exc:
        parser.error(f"Статистика недоступна — {exc}")
