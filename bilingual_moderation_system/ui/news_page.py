"""News desk with a scrollable analysis modal for each story."""
import streamlit as st
from services import database_service as db
from services import moderation_service as ms
from ui.theme import (
    section_label, page_header,
    extract_flagged_words, highlight_text,
)

SOURCE_LABELS = {
    'bbc': 'BBC', 'reuters': 'Reuters', 'ena.et': 'ENA',
    'addisstandard': 'Addis Standard', 'fanamc': 'Fana',
    'fanabc': 'Fana',
}


def _source_of(art):
    url = art.get('source_url', '') or ''
    text = art.get('raw_content', '') or ''
    low = url.lower()
    for key, label in SOURCE_LABELS.items():
        if key in low:
            return label
    for label in ('BBC', 'Reuters', 'ENA', 'Addis Standard', 'Fana'):
        if f' - {label}' in text or text.endswith(label):
            return label
    return url.split('/')[2] if '//' in url else 'Unknown'


def _fake_badge(status):
    return {
        'supported': ('Supported', '#3F8F6B'),
        'suspicious': ('Potential fake', '#C9832B'),
        'contradicted': ('Contradicted', '#C0392B'),
    }.get(status, ('Not analysed', '#8A97A8'))


def _hate_badge(status):
    return {
        'clean': ('Clean', '#3F8F6B'),
        'offensive': ('Offensive', '#C9832B'),
        'severe': ('Blocked', '#C0392B'),
    }.get(status, ('Not analysed', '#8A97A8'))


@st.dialog("Analysis report", width="large")
def _analysis_modal(article, audits):
    fake_reasons = [a['trigger_detail'] for a in audits
                    if a['matched_rule'] == 'fake_news_layer']
    hate_reasons = [a['trigger_detail'] for a in audits
                    if a['matched_rule'] == 'hate_speech_layer']
    flagged = extract_flagged_words(fake_reasons + hate_reasons)

    fake_label, fake_color = _fake_badge(article.get('fake_news_status'))
    hate_label, hate_color = _hate_badge(article.get('hate_status'))

    st.markdown(
        f'<span style="background:rgba(255,255,255,0.04);'
        f'border:1px solid {fake_color};color:{fake_color};'
        f'border-radius:4px;padding:3px 10px;font-size:0.85rem;'
        f'margin-right:8px;">Fake news: {fake_label}</span>'
        f'<span style="background:rgba(255,255,255,0.04);'
        f'border:1px solid {hate_color};color:{hate_color};'
        f'border-radius:4px;padding:3px 10px;font-size:0.85rem;">'
        f'Hate speech: {hate_label}</span>',
        unsafe_allow_html=True,
    )

    if article.get('hate_status') == 'severe':
        if not st.session_state.get(f"consented_{article['article_id']}"):
            st.markdown("""
            <div style="
                position: relative;
                border-radius: 14px;
                overflow: hidden;
                margin: 20px 0;
            ">
                <div style="
                    filter: blur(12px);
                    background: #121821;
                    padding: 30px;
                    border: 1px solid #232D3A;
                    border-radius: 14px;
                    user-select: none;
                    pointer-events: none;
                ">
                    <div style="color:#E6EAF0; line-height:1.8;">
                        """ + article['raw_content'] + """
                    </div>
                </div>
                <div style="
                    position: absolute;
                    top: 0; left: 0; right: 0; bottom: 0;
                    display: flex;
                    flex-direction: column;
                    align-items: center;
                    justify-content: center;
                    background: rgba(11, 15, 20, 0.88);
                    padding: 30px;
                    text-align: center;
                ">
                    <div style="font-size: 64px; line-height: 1;">&#9888;&#65039;</div>
                    <h2 style="color: #C0392B; margin: 16px 0 8px 0;
                               font-family: Georgia, serif;">
                        Viewer discretion advised
                    </h2>
                    <p style="color: #E6EAF0; max-width: 520px;
                              margin: 0 auto 20px auto; line-height: 1.6;">
                        This article contains severe targeted hate speech.
                        The content has been blocked to prevent harm.
                    </p>
                </div>
            </div>
            """, unsafe_allow_html=True)

            if st.button("I understand — show me the content",
                         key=f"consent_{article['article_id']}",
                         type="primary",
                         use_container_width=True):
                st.session_state[f"consented_{article['article_id']}"] = True
        else:
            section_label("Article")
            st.markdown(
                f'<div style="background:#121821;border:1px solid #232D3A;'
                f'border-radius:8px;padding:18px;line-height:1.8;'
                f'max-height:450px;overflow-y:auto;">'
                f'{article["raw_content"]}</div>',
                unsafe_allow_html=True,
            )

        section_label("Triggered rules")
        if hate_reasons:
            for r in hate_reasons:
                st.markdown(f"- {r}")
        else:
            st.caption("No hate-speech rules fired.")

        url = article.get('source_url') or ''
        if url.startswith('http'):
            st.link_button("Open original source", url)
        return

    section_label("Article with flagged phrases")
    highlighted = highlight_text(article['raw_content'], flagged)
    st.markdown(
        f'<div style="background:#121821;border:1px solid #232D3A;'
        f'border-radius:8px;padding:18px;line-height:1.8;'
        f'max-height:420px;overflow-y:auto;">{highlighted}</div>',
        unsafe_allow_html=True,
    )

    if flagged:
        section_label("What was flagged")
        for w in flagged[:15]:
            st.markdown(
                f'<span class="highlight-flag">{w}</span> '
                f'<span style="color:#8A97A8;font-size:0.85rem;">'
                f'— matched a moderation rule</span>',
                unsafe_allow_html=True,
            )

    section_label("Fake-news reasoning")
    if fake_reasons:
        for r in fake_reasons:
            st.markdown(f"- {r}")
    else:
        st.caption("No fake-news rules fired.")

    section_label("Hate-speech reasoning")
    if hate_reasons:
        for r in hate_reasons:
            st.markdown(f"- {r}")
    else:
        st.caption("No hate-speech rules fired.")

    section_label("Corroborating sources")
    corroborating = db.search_corroboration(
        [t.lower() for t in article['raw_content'].split()[:8]],
        article['language'],
        limit=5,
    )
    if corroborating:
        for c in corroborating:
            src = c.get('source_url', '')
            if src and src != article.get('source_url'):
                st.markdown(
                    f"- [{src}]({src}) — "
                    f"{c.get('raw_content', '')[:100]}…"
                )
    else:
        st.caption("No corroborating articles found in the database.")

    url = article.get('source_url') or ''
    if url.startswith('http'):
        st.link_button("Open original source", url)


def render():
    page_header(
        "News desk",
        "Fetch headlines from BBC, Reuters, ENA and Addis Standard, "
        "then analyse them for fake-news and hate-speech potential.",
    )

    # ---- Fetch / Analyse / Showcase ----
    with st.container(border=True):
        c1, c2, c3 = st.columns(3)

        with c1:
            if st.button("Fetch news via RSS", type="primary",
                         use_container_width=True):
                r = None
                with st.spinner("Fetching..."):
                    try:
                        from ingestion.pipeline import full_run
                        r = full_run()
                    except Exception as e:
                        st.error(f"Fetch failed: {e}")
                if r is not None:
                    if r.get('stored', 0) > 0:
                        st.toast(f"Added {r['stored']} articles")
                    else:
                        st.toast("No new articles available.")
                st.rerun()

        with c2:
            if st.button("Analyse all stories", use_container_width=True):
                n = None
                with st.spinner("Analysing with SWI-Prolog..."):
                    try:
                        n = ms.classify_all_articles()
                    except Exception as e:
                        st.error(f"Analysis failed: {e}")
                if n is not None:
                    st.toast(f"Analysed {n} stories.")
                st.rerun()

        with c3:
            if st.button("Load showcase", use_container_width=True):
                r = None
                with st.spinner("Loading showcase and fetching RSS..."):
                    try:
                        from database.seed_showcase import seed_showcase
                        r = seed_showcase()
                    except Exception as e:
                        st.error(f"Showcase load failed: {e}")
                if r is not None:
                    added = r.get('articles_added', 0)
                    rss = r.get('rss_stored', 0)
                    total = added + rss
                    if total > 0:
                        st.toast(f"Added {total} articles")
                    else:
                        st.toast("Showcase already loaded.")
                st.rerun()

    # ---- Filters ----
    with st.container(border=True):
        fc1, fc2, fc3, fc4 = st.columns([1, 1, 1, 2])
        lang = fc1.selectbox("Language", ["All", "english", "amharic"],
                             key="news_lang")
        src = fc2.selectbox(
            "Source",
            ["All", "BBC", "Reuters", "ENA", "Addis Standard", "Fana"],
            key="news_src",
        )
        fake_filter = fc3.selectbox(
            "Fake news",
            ["All", "supported", "suspicious", "contradicted", "unanalysed"],
            key="news_fake_filter",
        )
        search = fc4.text_input(
            "Search headlines", key="news_search",
            placeholder="Type a keyword...",
        )

    articles = db.get_articles(
        limit=600,
        language=None if lang == "All" else lang,
    )
    if src != "All":
        articles = [a for a in articles if _source_of(a) == src]
    if fake_filter != "All":
        if fake_filter == "unanalysed":
            articles = [a for a in articles if not a.get('fake_news_status')]
        else:
            articles = [a for a in articles
                        if a.get('fake_news_status') == fake_filter]
    if search:
        q = search.lower()
        articles = [a for a in articles if q in a['raw_content'].lower()]

    section_label(f"{len(articles)} stories")

    if not articles:
        st.info("No stories yet. Click 'Fetch news via RSS' or 'Load showcase'.")
        return

    for art in articles:
        source = _source_of(art)
        fake_label, fake_color = _fake_badge(art.get('fake_news_status'))
        hate_label, hate_color = _hate_badge(art.get('hate_status'))

        with st.container(border=True):
            if art.get('hate_status') == 'severe':
                st.markdown(
                    f'<div style="filter:blur(6px);user-select:none;'
                    f'pointer-events:none;color:#E6EAF0;line-height:1.6;">'
                    f'{art["raw_content"][:200]}…</div>',
                    unsafe_allow_html=True,
                )
                st.markdown(
                    '<div style="color:#C0392B;font-size:0.8rem;'
                    'margin-top:6px;">&#9888;&#65039; Blocked — '
                    'click "View analysis" for details</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f'<div class="news-headline">{art["raw_content"][:200]}'
                    f'{"…" if len(art["raw_content"]) > 200 else ""}</div>',
                    unsafe_allow_html=True,
                )

            st.markdown(
                f'<div style="display:flex; gap:10px; margin-top:10px;">'
                f'<div style="flex:1; background:rgba(255,255,255,0.03); '
                f'border-left:3px solid {fake_color}; padding:8px 12px; '
                f'border-radius:4px;">'
                f'<div style="font-size:0.65rem; color:#8A97A8; '
                f'text-transform:uppercase; letter-spacing:0.05em;">'
                f'Fake news</div>'
                f'<div style="font-size:0.95rem; color:{fake_color}; '
                f'font-weight:600;">{fake_label}</div></div>'
                f'<div style="flex:1; background:rgba(255,255,255,0.03); '
                f'border-left:3px solid {hate_color}; padding:8px 12px; '
                f'border-radius:4px;">'
                f'<div style="font-size:0.65rem; color:#8A97A8; '
                f'text-transform:uppercase; letter-spacing:0.05em;">'
                f'Hate speech</div>'
                f'<div style="font-size:0.95rem; color:{hate_color}; '
                f'font-weight:600;">{hate_label}</div></div>'
                f'</div>',
                unsafe_allow_html=True,
            )

            meta = st.columns([1, 1, 1])
            meta[0].caption(f"Source: {source}")
            meta[1].caption(f"Lang: {art['language'].title()}")
            meta[2].caption(art['processed_at'][:10])

            url = art.get('source_url') or ''
            if url.startswith('http'):
                st.markdown(
                    f'<div style="font-size:0.72rem; color:#5C6877; '
                    f'margin-top:4px; word-break:break-all;">{url}</div>',
                    unsafe_allow_html=True,
                )

            ac1, ac2, ac3 = st.columns(3)
            if ac1.button(
                "View analysis",
                key=f"analysis_{art['article_id']}",
                type="primary",
                use_container_width=True,
                disabled=not (art.get('fake_news_status')
                              or art.get('hate_status')),
            ):
                audits = db.get_audit_for_article(art['article_id'])
                _analysis_modal(art, audits)

            if ac2.button(
                "Verify this story",
                key=f"verify_{art['article_id']}",
                use_container_width=True,
            ):
                st.session_state['pending_verify_text'] = art['raw_content']
                st.session_state['pending_verify_url'] = url
                st.session_state['navigate_to'] = "Verify a story"
                st.rerun()

            if ac3.button(
                "Hate-speech check",
                key=f"hate_{art['article_id']}",
                use_container_width=True,
            ):
                st.session_state['pending_hate_text'] = art['raw_content']
                st.session_state['navigate_to'] = "Hate speech"
                st.rerun()