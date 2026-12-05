#!/usr/bin/env python3
"""Read the most recently active top-level session with a pinned model; never write the store."""
import sqlite3
import sys
from pathlib import Path

def last_model(db):
    db = Path(db).expanduser().resolve()
    if not db.is_file():
        raise FileNotFoundError(db)
    with sqlite3.connect(db.as_uri() + "?mode=ro", uri=True, timeout=5) as conn:
        conn.execute("PRAGMA query_only=ON")
        row = conn.execute("""
            SELECT s.pinned_model FROM session s
            WHERE s.parent_session_id IS NULL AND s.archived = 0
              AND s.pinned_model IS NOT NULL AND trim(s.pinned_model) != ''
            ORDER BY COALESCE(
                (SELECT MAX(m.created_at) FROM message m
                 WHERE m.session_id = s.id AND m.active = 1), s.created_at
            ) DESC, s.rowid DESC
            LIMIT 1
        """).fetchone()
    return row[0] if row else ""

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: last_forge_model.py PATH_TO_FORGE_DB")
    try:
        print(last_model(sys.argv[1]))
    except (OSError, sqlite3.Error) as exc:
        print(f"Forge model restore: {exc}", file=sys.stderr)
        sys.exit(1)
