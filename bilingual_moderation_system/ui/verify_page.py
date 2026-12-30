"""Verify page: URL-first, DB lookup, modal report, redirect to hate check."""
import re
import streamlit as st
from services import moderation_service as ms
from services import database_service as db
from core.language_detector import detect_language
from ui.theme import page_header, verdict_banner, section_label


def _highlight_tokens(text, flagged_words):
    if not flagged_words:
        return text
    pattern = r'\b(' + '|'.join(re.escape(w) for w in flagged_words) + r')\b'
    return re.sub(
        pattern,
        r'<span class="highlight-flag">\1</span>',
        text,
        flags=re.IGNORECASE,
    )


def _extract_flagged_from_reasons(reasons):
    flagged = []
    for r in reasons:
        m = re.search(r"'([^']+)'", r)
        if m:
            flagged.append(m.group(1))
    return flagged


def render():
    page_header(
        "Verify a story",
        "Paste a link or the full text. The system checks factual "
        "contradictions, corroboration, source credibility and clickbait cues.",
    )

    # Handle pending redirect from News page / modal
    if 'pending_verify_text' in st.session_state:
        st.session_state['verify_text'] = st.session_state.pop(
            'pending_verify_text')
    if 'pending_verify_url' in st.session_state:
        st.session_state['verify_url'] = st.session_state.pop(
            'pending_verify_url')

    if 'verify_text' not in st.session_state:
        st.session_state['verify_text'] = ''
    if 'verify_url' not in st.session_state:
        st.session_state['verify_url'] = ''

    with st.container(border=True):
        with st.form("verify_form", clear_on_submit=False):
            url = st.text_input(
                "Source URL (primary)",
                value=st.session_state.get('verify_url', ''),
                placeholder="https://www.bbc.com/news/...",
                key="v_url",
            )
            text = st.text_area(
                "Article text",
                height=180,
                key="verify_text",
                placeholder="Paste the full article or claim here...",
            )
            c1, c2 = st.columns([1, 1])
            lang_override = c1.selectbox(
                "Language", ["Auto-detect", "english", "amharic"]
            )
            submitted = c2.form_submit_button(
                "Verify", type="primary", use_container_width=True
            )

    if not submitted:
        return

    # --- Resolve text: use pasted text, or DB lookup for the URL ---
    source_text = text.strip()
    if not source_text and url.strip():
        stored = db.find_article_by_url(url.strip())
        if stored:
            source_text = stored['raw_content']
        else:
            st.warning(
                "No stored text for that URL. Paste the article text to verify."
            )
            return

    if not source_text:
        st.error("Provide a URL with stored text, or paste the article text.")
        return

    lang = (lang_override if lang_override != "Auto-detect"
            else detect_language(source_text))
    if lang == 'unknown':
        lang = 'english'

    with st.spinner("Evaluating with SWI-Prolog..."):
        try:
            result = ms.verify_news_claim(source_text, url or None, lang)
        except Exception as e:
            st.error(f"Verification failed: {e}")
            return

    @st.dialog("Verification report", width="large")
    def report_modal():
        # Check if this article was blocked by hate speech
        if result.get('blocked'):
            verdict_banner(
                'blocked',
                'Content blocked',
                'This article contains severe targeted hate speech. '
                'The text cannot be displayed, shared, or reposted.',
            )
            section_label("Triggered rules")
            for r in result.get('reasons', []):
                st.markdown(f"- {r}")
            if url:
                st.link_button("Open original source", url)
            return

        # ... rest of the normal modal logic
    report_modal()