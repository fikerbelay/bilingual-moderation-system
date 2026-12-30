"""Settings — system info, RSS feeds, reset button."""
import streamlit as st
from services import database_service as db
from ingestion import rss_fetcher
from database.db import DB_PATH
from ui.theme import page_header, section_label


def render():
    page_header("Settings", "System information and news sources.")

    # ---------- Reset user-added articles ----------
    section_label("Clean slate")
    with st.container(border=True):
        st.caption(
            "Removes articles fetched via RSS, keeping only the showcase "
            "articles. Useful before a demo."
        )
        if st.button("Reset user-added articles", type="secondary"):
            with st.spinner("Cleaning..."):
                from database.db import get_connection
                conn = get_connection()
                try:
                    # Delete articles that are NOT showcase (fetched from RSS)
                    conn.execute(
                        "DELETE FROM lexicon_audit WHERE article_id IN "
                        "(SELECT article_id FROM articles "
                        "WHERE is_showcase = 0)"
                    )
                    conn.execute(
                        "DELETE FROM articles WHERE is_showcase = 0"
                    )
                    conn.commit()
                finally:
                    conn.close()
            st.success("User-added articles removed. Showcase preserved.")
            st.rerun()

    # ---------- System info ----------
    section_label("System")
    stats = db.get_statistics()
    c1, c2 = st.columns(2)
    c1.metric("Total records", stats['total_articles'])
    c2.metric("Verified facts", stats['total_verified_facts'])
    st.write(f"**Database:** `{DB_PATH}`")
    st.write("**Reasoning engine:** SWI-Prolog via PySwip")
    st.write("**UI:** Streamlit")

    # ---------- RSS feeds ----------
    section_label("RSS feeds")
    st.caption(
        "These are the feeds used by the ingestion pipeline. "
        "Run ingestion from the News desk page."
    )
    for name, urls in rss_fetcher.DEFAULT_FEEDS.items():
        if isinstance(urls, str):
            urls = [urls]
        st.markdown(f"**{name}**")
        for url in urls:
            st.markdown(f"  - `{url}`")