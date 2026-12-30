"""One-time migration: add is_showcase column to articles table."""
from database.db import get_connection

conn = get_connection()
try:
    cols = [r['name'] for r in conn.execute(
        "PRAGMA table_info(articles)"
    ).fetchall()]
    if 'is_showcase' not in cols:
        conn.execute(
            "ALTER TABLE articles ADD COLUMN is_showcase INTEGER DEFAULT 0"
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_articles_showcase "
            "ON articles(is_showcase, processed_at DESC)"
        )
        conn.commit()
        print("Added is_showcase column.")
    else:
        print("Column already exists.")
finally:
    conn.close()