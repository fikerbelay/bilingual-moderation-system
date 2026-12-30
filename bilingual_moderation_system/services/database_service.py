"""High-level database helpers for articles, facts, and audit logs."""
from database.db import get_connection, db_cursor
from datetime import datetime


def insert_article(source_url, language, raw_content,
                   hate_status=None, fake_news_status=None,
                   moderated_output=None, is_showcase=0, priority=99):
    with db_cursor() as c:
        c.execute(
            """INSERT INTO articles
               (source_url, language, raw_content, hate_status,
                fake_news_status, moderated_output, processed_at,
                is_showcase, priority)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (source_url, language, raw_content, hate_status,
             fake_news_status, moderated_output,
             datetime.now().isoformat(), is_showcase, priority)
        )
        return c.lastrowid


def insert_audit(article_id, matched_rule, trigger_detail):
    with db_cursor() as c:
        c.execute(
            "INSERT INTO lexicon_audit (article_id, matched_rule, trigger_detail) "
            "VALUES (?, ?, ?)",
            (article_id, matched_rule, trigger_detail)
        )


def clear_audit_for_article(article_id):
    with db_cursor() as c:
        c.execute(
            "DELETE FROM lexicon_audit WHERE article_id = ?",
            (article_id,)
        )


def update_article_status(article_id, fake_news_status=None,
                          hate_status=None, priority=None):
    with db_cursor() as c:
        if fake_news_status is not None:
            c.execute(
                "UPDATE articles SET fake_news_status = ? WHERE article_id = ?",
                (fake_news_status, article_id),
            )
        if hate_status is not None:
            c.execute(
                "UPDATE articles SET hate_status = ? WHERE article_id = ?",
                (hate_status, article_id),
            )
        if priority is not None:
            c.execute(
                "UPDATE articles SET priority = ? WHERE article_id = ?",
                (priority, article_id),
            )


def insert_verified_fact(language, subject, attribute, status_value, source_url):
    with db_cursor() as c:
        c.execute(
            """INSERT INTO verified_facts
               (language, subject, attribute, status_value, source_url, recorded_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (language, subject, attribute, status_value, source_url,
             datetime.now().isoformat())
        )
        return c.lastrowid


def get_all_verified_facts():
    conn = get_connection()
    try:
        cur = conn.execute("SELECT * FROM verified_facts ORDER BY recorded_at DESC")
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()


def get_articles(limit=200, language=None, source_contains=None):
    """Priority-sorted: severe → offensive → contradicted → suspicious → clean.
    Within each priority, showcase articles first, then newest."""
    conn = get_connection()
    try:
        q = "SELECT * FROM articles WHERE 1=1"
        params = []
        if language:
            q += " AND language = ?"
            params.append(language)
        if source_contains:
            q += " AND source_url LIKE ?"
            params.append(f"%{source_contains}%")
        q += " ORDER BY priority ASC, is_showcase DESC, processed_at DESC LIMIT ?"
        params.append(limit)
        cur = conn.execute(q, params)
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()


def get_article_by_id(article_id):
    conn = get_connection()
    try:
        cur = conn.execute("SELECT * FROM articles WHERE article_id = ?", (article_id,))
        row = cur.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def find_article_by_url(url):
    if not url:
        return None
    conn = get_connection()
    try:
        cur = conn.execute(
            "SELECT * FROM articles WHERE source_url = ? LIMIT 1", (url,)
        )
        row = cur.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def get_audit_for_article(article_id):
    conn = get_connection()
    try:
        cur = conn.execute(
            "SELECT * FROM lexicon_audit WHERE article_id = ?", (article_id,)
        )
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()


def get_statistics():
    conn = get_connection()
    try:
        stats = {}
        stats['total_articles'] = conn.execute(
            "SELECT COUNT(*) c FROM articles"
        ).fetchone()['c']
        stats['fake_news_detected'] = conn.execute(
            "SELECT COUNT(*) c FROM articles WHERE fake_news_status = 'contradicted'"
        ).fetchone()['c']
        stats['hate_speech_detected'] = conn.execute(
            "SELECT COUNT(*) c FROM articles WHERE hate_status IN ('offensive','severe')"
        ).fetchone()['c']
        stats['total_verified_facts'] = conn.execute(
            "SELECT COUNT(*) c FROM verified_facts"
        ).fetchone()['c']
        stats['by_language'] = {
            row['language']: row['c']
            for row in conn.execute(
                "SELECT language, COUNT(*) c FROM articles GROUP BY language"
            ).fetchall()
        }
        return stats
    finally:
        conn.close()


def search_corroboration(tokens, language, limit=10):
    """Return articles whose raw_content matches any significant token."""
    if not tokens:
        return []
    sig = [t for t in tokens if len(t) >= 4][:5]
    if not sig:
        sig = tokens[:3]
    if not sig:
        return []
    conn = get_connection()
    try:
        conds = " OR ".join(["LOWER(raw_content) LIKE ?"] * len(sig))
        params = [f"%{t.lower()}%" for t in sig]
        q = f"SELECT * FROM articles WHERE ({conds}) AND language = ? LIMIT ?"
        params.extend([language, limit])
        cur = conn.execute(q, params)
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()