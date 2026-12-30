"""
Orchestrates the full moderation flow: language detection → preprocessing →
Prolog inference → SQLite persistence. Also syncs verified facts into Prolog.
"""
from core import verification
from core import hate_speech_checker
from services import prolog_bridge
from services import database_service as db


def verify_news_claim(text, source_url=None, language_override=None):
    return verification.verify(text, source_url, language_override)


def check_hate_speech(text, language_override=None):
    return hate_speech_checker.check(text, language_override)


def sync_facts_to_prolog():
    """Clear dynamic facts and re-assert all verified_facts from SQLite."""
    prolog_bridge.clear_verified_facts()
    facts = db.get_all_verified_facts()
    for f in facts:
        prolog_bridge.assert_verified_fact(
            f['subject'], f['attribute'], f['status_value']
        )
    return len(facts)


def _priority_for(fake_status, hate_status):
    """Lower = appears higher in the list."""
    if hate_status == 'severe':
        return 1
    if hate_status == 'offensive':
        return 2
    if fake_status == 'contradicted':
        return 3
    if fake_status == 'suspicious':
        return 4
    return 99


def analyze_article_text(text, source_url, language):
    """Run Prolog without creating a new DB record. Returns full analysis."""
    from core.preprocessing import preprocess
    from services import prolog_bridge as pb
    from urllib.parse import urlparse

    pre = preprocess(text)
    tokens = [t.lower() for t in pre['tokens']]

    domain = 'unknown'
    if source_url:
        try:
            domain = (urlparse(source_url).hostname or 'unknown').lower()
            domain = domain.replace('www.', '')
        except Exception:
            pass

    corroboration = len(db.search_corroboration(tokens, language))
    fake = pb.evaluate_news(language, tokens, domain, corroboration)
    hate = pb.evaluate_hate(language, tokens)

    return {
        'fake_news_status': fake['verdict'],
        'hate_status': hate['severity'],
        'fake_reasons': fake.get('reasons', []),
        'hate_reasons': hate.get('reasons', []),
        'corroboration_count': corroboration,
        'priority': _priority_for(fake['verdict'], hate['severity']),
    }


def classify_all_articles():
    """Classify every article; store verdicts, priority, and audit log."""
    articles = db.get_articles(limit=2000)
    count = 0
    for art in articles:
        try:
            result = analyze_article_text(
                art['raw_content'], art.get('source_url'), art['language']
            )
            db.update_article_status(
                art['article_id'],
                fake_news_status=result['fake_news_status'],
                hate_status=result['hate_status'],
                priority=result['priority'],
            )
            db.clear_audit_for_article(art['article_id'])
            for reason in result['fake_reasons']:
                db.insert_audit(art['article_id'], 'fake_news_layer', reason)
            for reason in result['hate_reasons']:
                db.insert_audit(art['article_id'], 'hate_speech_layer', reason)
            count += 1
        except Exception:
            continue
    return count