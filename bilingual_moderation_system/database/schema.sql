-- Bilingual moderation system schema
CREATE TABLE IF NOT EXISTS articles (
    article_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    source_url       TEXT,
    language         TEXT,
    raw_content      TEXT,
    hate_status      TEXT,
    fake_news_status TEXT,
    moderated_output TEXT,
    processed_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_showcase      INTEGER DEFAULT 0,
    priority         INTEGER DEFAULT 99
);

CREATE TABLE IF NOT EXISTS verified_facts (
    fact_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    language      TEXT,
    subject       TEXT,
    attribute     TEXT,
    status_value  TEXT,
    source_url    TEXT,
    recorded_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS lexicon_audit (
    log_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    article_id     INTEGER,
    matched_rule   TEXT,
    trigger_detail TEXT,
    FOREIGN KEY (article_id) REFERENCES articles(article_id)
);

CREATE INDEX IF NOT EXISTS idx_articles_language ON articles(language);
CREATE INDEX IF NOT EXISTS idx_articles_priority ON articles(priority, is_showcase, processed_at);
CREATE INDEX IF NOT EXISTS idx_facts_subject ON verified_facts(subject);
CREATE INDEX IF NOT EXISTS idx_audit_article ON lexicon_audit(article_id);