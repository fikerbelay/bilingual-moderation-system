CREATE TABLE IF NOT EXISTS dynamic_lexicon (
    entry_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    word           TEXT NOT NULL,
    category       TEXT NOT NULL,   -- 'offensive_en', 'severe_en',
                                    -- 'offensive_am', 'severe_am',
                                    -- 'protected_group', 'clickbait_en',
                                    -- 'clickbait_am', 'negation_en', 'negation_am'
    language       TEXT,            -- 'english', 'amharic', or NULL for group
    added_by       TEXT DEFAULT 'user',
    added_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(word, category)
);

CREATE INDEX IF NOT EXISTS idx_dynlex_word ON dynamic_lexicon(word);