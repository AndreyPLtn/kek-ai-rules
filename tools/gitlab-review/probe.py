#!/usr/bin/env python3
"""Read one review identity from a local inbox without contacting GitLab."""
import json
import os
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import reviews


def inspect(request):
    if (request["operation"] != "read" or request["kind"] != "review"
            or request["provider"] != "gitlab" or not request["via"].startswith("cli:")):
        return "unsupported"
    host = os.environ.get("REVIEW_HOST")
    workspace = os.environ.get("REVIEW_ROOT")
    if not host or not workspace:
        return "unavailable"
    root = Path(workspace).resolve(strict=True)
    state = Path(os.environ.get("REVIEW_STATE", Path.home() / ".local/state/agent-reviews"))
    path = reviews.inbox_path(root, host, state)
    if not path.is_file():
        return "unavailable"
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        row = db.execute("SELECT items FROM snapshot").fetchone()
        if not row:
            return "unavailable"
        for item in json.loads(row[0]).values():
            if (item["project"] == request["container"]
                    and reviews.identity(item) == request["resource"] and item["threads"]):
                return "available"
    # The inbox covers only a subset of reviews.
    return "partial"


if __name__ == "__main__":
    try:
        request = json.load(sys.stdin)
        status = inspect(request)
        print(json.dumps(dict(source=request["source"], resource=request["resource"], status=status)))
    except (OSError, sqlite3.Error, KeyError, TypeError, ValueError):
        sys.exit(1)
