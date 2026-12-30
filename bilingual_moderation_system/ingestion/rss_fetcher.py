"""RSS fetcher — each call adds ~10 new articles, additive."""
import logging
import re
import feedparser
from core.language_detector import detect_language

DEFAULT_FEEDS = {
    'BBC': [
        'http://feeds.bbci.co.uk/news/world/africa/rss.xml',
        'http://feeds.bbci.co.uk/amharic/rss.xml',
    ],
    'Reuters': [
        'https://news.google.com/rss/search?q=when:14d+site:reuters.com+Africa&hl=en-US&gl=US&ceid=US:en',
    ],
    'ENA': [
        'https://www.ena.et/web/amh/feed',
        'https://www.ena.et/web/eng/feed',
    ],
    'Addis Standard': [
        'https://addisstandard.com/feed/',
    ],
}

# How many new articles to try and add per button press
FETCH_BATCH_SIZE = 20
# Fetch more candidates than we store, so dedup still leaves us with ~10
CANDIDATE_MULTIPLIER = 4


def _clean_html(text):
    if not text:
        return ''
    from html import unescape
    text = unescape(text)
    text = re.sub(r'<[^>]+>', ' ', text)
    text = re.sub(r'&[a-zA-Z]+;', ' ', text)
    return re.sub(r'\s+', ' ', text).strip()


def fetch_feed(name, url, max_entries=20):
    try:
        feed = feedparser.parse(url)
        if feed.bozo and not feed.entries:
            logging.warning(f"Feed unavailable: {name} ({url})")
            return []
        results = []
        for e in feed.entries[:max_entries]:
            title = _clean_html(e.get('title', ''))
            description = _clean_html(
                e.get('summary', '') or e.get('description', '')
            )
            combined = (title + ' ' + description).strip()
            if combined and detect_language(combined) == 'oromo':
                continue
            results.append({
                'source': name,
                'title': title,
                'link': e.get('link', ''),
                'published': e.get('published', ''),
                'description': description,
            })
        return results
    except Exception as e:
        logging.error(f"Feed error for {name} ({url}): {e}")
        return []


def fetch_all_feeds(feeds=None, max_total=None):
    """Fetch across all feeds. If max_total given, stop after that many."""
    feeds = feeds or DEFAULT_FEEDS
    all_articles = []
    per_source = {}
    seen_links = set()

    # Round-robin between sources so no single source dominates
    source_lists = {}
    for name, urls in feeds.items():
        if isinstance(urls, str):
            urls = [urls]
        pool = []
        for url in urls:
            pool.extend(fetch_feed(name, url))
        source_lists[name] = pool
        per_source[name] = 0

    # Interleave sources
    while True:
        added_this_round = False
        for name, pool in source_lists.items():
            if max_total and len(all_articles) >= max_total:
                break
            while pool:
                art = pool.pop(0)
                link = art.get('link', '')
                if not link or link in seen_links:
                    continue
                seen_links.add(link)
                all_articles.append(art)
                per_source[name] += 1
                added_this_round = True
                break
            if max_total and len(all_articles) >= max_total:
                break
        if not added_this_round or (max_total and len(all_articles) >= max_total):
            break

    return {
        'articles': all_articles,
        'per_source': per_source,
        'total': len(all_articles),
    }