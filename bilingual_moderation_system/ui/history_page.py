"""Moderation history — searchable, with audit trail."""
import streamlit as st
from services import database_service as db
from ui.theme import page_header, section_label


def render():
    page_header("History", "Every verification and hate-speech check.")

    c1, c2 = st.columns(2)
    lang = c1.selectbox("Language", ["All", "english", "amharic"])
    search = c2.text_input("Search text")

    articles = db.get_articles(
        limit=300,
        language=None if lang == "All" else lang,
    )
    if search:
        q = search.lower()
        articles = [a for a in articles if q in a['raw_content'].lower()]

    section_label(f"{len(articles)} records")

    for art in articles:
        with st.container(border=True):
            c1, c2 = st.columns([4, 1])
            with c1:
                st.markdown(
                    f'<div class="news-headline">'
                    f'{art["raw_content"][:120]}…</div>',
                    unsafe_allow_html=True,
                )
                st.caption(
                    f"{art['language'].title()} · "
                    f"{art['processed_at'][:16]}"
                )
            with c2:
                if art.get('fake_news_status'):
                    st.write(f"**Fake:** {art['fake_news_status']}")
                if art.get('hate_status'):
                    st.write(f"**Hate:** {art['hate_status']}")

            with st.expander("Full record"):
                st.write(art['raw_content'])
                st.caption(f"Source: {art.get('source_url', 'N/A')}")
                audits = db.get_audit_for_article(art['article_id'])
                if audits:
                    section_label("Audit trail")
                    for a in audits:
                        st.markdown(
                            f"- `{a['matched_rule']}` — {a['trigger_detail']}"
                        )