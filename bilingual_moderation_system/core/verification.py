"""
Verification coordinator: prepares text, requests Prolog verdicts,
and returns structured results. Delegates all reasoning to Prolog.
"""
from core.preprocessing import preprocess
from core.language_detector import detect_language
from services import prolog_bridge
from services import database_service as db
from urllib.parse import urlparse


def extract_domain(url):
    if not url:
        return 'unknown'
    try:
        host = (urlparse(url).hostname or 'unknown').lower().replace('www.', '')
        return host
    except Exception:
        return 'unknown'


def verify(text, source_url=None, language_override=None):
    if not text or not text.strip():
        raise ValueError("Input text cannot be empty")

    language = language_override or detect_language(text)
    if language == 'unknown':
        language = 'english'

    pre = preprocess(text)
    tokens = [t.lower() for t in pre['tokens']]
    source_domain = extract_domain(source_url)

    # Layer 2 corroboration: count DB articles matching significant tokens
    corroborating = db.search_corroboration(tokens, language)
    corroboration_count = len(corroborating)

    # Ask SWI-Prolog for the full multi-layer verdict
    verdict = prolog_bridge.evaluate_news(
        language, tokens, source_domain, corroboration_count
    )

    # Persist
    article_id = db.insert_article(
        source_url=source_url or 'user-submitted',
        language=language,
        raw_content=text,
        fake_news_status=verdict['verdict'],
    )
    for reason in verdict['reasons']:
        db.insert_audit(article_id, 'fake_news_layer', reason)

    return {
        'article_id': article_id,
        'language': language,
        'verdict': verdict['verdict'],
        'reasons': verdict['reasons'],
        'corroboration_count': corroboration_count,
        'supporting_articles': corroborating[:5],
        'tokens': pre['tokens'],
    }