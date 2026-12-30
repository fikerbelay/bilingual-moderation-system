"""
Ingestion pipeline. Can be executed standalone:
    python -m ingestion.pipeline
"""
from ingestion import rss_fetcher
from services.news_service import run_ingestion
from core.preprocessing import normalize_text
from core.language_detector import detect_language
from services import database_service as db
from database.db import initialize_database
from services import prolog_bridge
from services import moderation_service as ms


def full_run(feeds=None):
    initialize_database()
    prolog_bridge.init_prolog()
    ms.sync_facts_to_prolog()
    return run_ingestion(feeds)


if __name__ == '__main__':
    print("Starting RSS ingestion...")
    result = full_run()
    print(f"Ingestion complete: {result}")