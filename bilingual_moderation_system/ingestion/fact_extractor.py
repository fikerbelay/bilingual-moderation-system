"""
Fact extractor.

IMPORTANT: Automatic semantic fact extraction from arbitrary headlines is
unreliable with symbolic tools alone. Per the project requirements, this
module exposes a manual review mechanism — a human moderator approves a
(headline, source_url) pair and records the structured entity fact.

This is honest engineering: we do NOT fabricate "verified facts" from
arbitrary RSS text.
"""
from services import database_service as db


def add_manual_fact(subject, attribute, status_value, language, source_url):
    """Record a human-approved verified fact."""
    return db.insert_verified_fact(
        language=language,
        subject=subject.strip().lower(),
        attribute=attribute.strip().lower(),
        status_value=status_value.strip().lower(),
        source_url=source_url.strip(),
    )


def list_facts():
    return db.get_all_verified_facts()


def suggest_facts_from_articles(articles):
    """Deliberately returns nothing; facts must be human-approved."""
    return []