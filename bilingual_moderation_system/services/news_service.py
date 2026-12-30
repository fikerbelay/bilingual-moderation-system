"""RSS ingestion service — every fetched article is classified immediately."""
from ingestion import rss_fetcher
from core.preprocessing import normalize_text
from core.language_detector import detect_language
from services import database_service as db
from services import moderation_service as ms


def run_ingestion(feeds=None):
    existing = {a['source_url'] for a in db.get_articles(limit=20000)}

    candidate_limit = (rss_fetcher.FETCH_BATCH_SIZE
                       * rss_fetcher.CANDIDATE_MULTIPLIER)
    result = rss_fetcher.fetch_all_feeds(feeds, max_total=candidate_limit)
    articles = result['articles']

    stored = 0
    per_source_stored = {}
    newly_inserted_ids = []

    for art in articles:
        if stored >= rss_fetcher.FETCH_BATCH_SIZE:
            break
        link = art.get('link', '')
        if not link or link in existing:
            continue
        combined = normalize_text(
            (art.get('title', '') + ' ' + art.get('description', '')).strip()
        )
        if not combined:
            continue
        language = detect_language(combined)
        if language == 'oromo':
            continue
        if language == 'unknown':
            language = 'english'

        aid = db.insert_article(
            source_url=link,
            language=language,
            raw_content=combined,
            is_showcase=0,
            priority=99,
        )
        newly_inserted_ids.append((aid, combined, link, language))
        existing.add(link)
        stored += 1
        per_source_stored[art.get('source', '?')] = (
            per_source_stored.get(art.get('source', '?'), 0) + 1
        )

    # Classify each newly fetched article so its badge and priority are set
    synced = ms.sync_facts_to_prolog()
    for aid, text, url, lang in newly_inserted_ids:
        try:
            res = ms.analyze_article_text(text, url, lang)
            db.update_article_status(
                aid,
                fake_news_status=res['fake_news_status'],
                hate_status=res['hate_status'],
                priority=res['priority'],
            )
            db.clear_audit_for_article(aid)
            for reason in res['fake_reasons']:
                db.insert_audit(aid, 'fake_news_layer', reason)
            for reason in res['hate_reasons']:
                db.insert_audit(aid, 'hate_speech_layer', reason)
        except Exception:
            continue

    return {
        'fetched': len(articles),
        'stored': stored,
        'facts_synced': synced,
        'per_source': per_source_stored,
    }