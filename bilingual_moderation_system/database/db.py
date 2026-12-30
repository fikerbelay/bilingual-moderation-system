"""Database module: connection management, schema initialization, helpers."""
import sqlite3
import os
from contextlib import contextmanager

DB_PATH = os.path.join(os.path.dirname(__file__), 'moderation_system.db')
SCHEMA_PATH = os.path.join(os.path.dirname(__file__), 'schema.sql')


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    return conn


@contextmanager
def db_cursor():
    """Yield a cursor; commit on success, rollback on error."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        yield cursor
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def initialize_database():
    """Create tables/indexes if missing. Preserves existing data.
    Also runs migrations to add new columns for older DBs."""
    with open(SCHEMA_PATH, 'r', encoding='utf-8') as f:
        schema = f.read()
    conn = get_connection()
    try:
        conn.executescript(schema)
        cols = [r['name'] for r in conn.execute(
            "PRAGMA table_info(articles)"
        ).fetchall()]
        if 'is_showcase' not in cols:
            conn.execute(
                "ALTER TABLE articles ADD COLUMN is_showcase INTEGER DEFAULT 0"
            )
        if 'priority' not in cols:
            conn.execute(
                "ALTER TABLE articles ADD COLUMN priority INTEGER DEFAULT 99"
            )
        conn.commit()
    finally:
        conn.close()