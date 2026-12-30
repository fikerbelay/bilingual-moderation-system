"""Dashboard — intro, clickable feature cards, recent activity only."""
import streamlit as st
from services import database_service as db
from ui.theme import page_header, section_label

FEATURES = [
    ("Verify a story",
     "Four-layer fake-news check with highlighted explanations.",
     "Verify a story"),
    ("Hate speech check",
     "Mask slurs with *** and block severe targeted content.",
     "Hate speech"),
    ("News desk",
     "Fetch and analyse real headlines from BBC, Reuters, ENA and Addis Standard.",
     "News desk"),
    ("History",
     "Inspect previous moderation verdicts and their audit trail.",
     "History"),
]


def _go_to(page_name):
    st.session_state['navigate_to'] = page_name
    st.rerun()


def render():
    page_header(
        "Moderation Desk",
        "A bilingual fact-checking and hate-speech workspace for English and Amharic.",
    )

    st.markdown("""
    <div style="background:linear-gradient(135deg,#121821 0%,#18202B 100%);
                border:1px solid #232D3A;border-radius:14px;
                padding:34px 36px;margin-bottom:26px;">
        <div style="font-family:Georgia,serif;font-size:1.5rem;
                    color:#E6EAF0;margin-bottom:10px;">
            What this system does
        </div>
        <div style="color:#8A97A8;line-height:1.7;max-width:760px;">
            Submit a claim or a link from the news desk. The system detects the
            language, normalises Amharic Fidel variants, and evaluates the text
            with SWI-Prolog across four verification layers: factual
            contradiction, cross-source corroboration, source credibility and
            clickbait cues. A second step checks for offensive and severe hate
            speech, with masking or blocking depending on severity.
        </div>
    </div>
    """, unsafe_allow_html=True)

    cols = st.columns(len(FEATURES))
    for col, (title, desc, target) in zip(cols, FEATURES):
        with col:
            with st.container(border=True):
                st.markdown(f"### {title}")
                st.caption(desc)
                if st.button(
                    "Open →",
                    key=f"card_btn_{target}",
                    use_container_width=True,
                    type="primary",
                ):
                    _go_to(target)

    st.markdown("---")
    section_label("Recent activity")
    recent = db.get_articles(limit=5)
    if not recent:
        st.caption("No activity yet. Go to the News desk to fetch or load news.")
        return
    for art in recent:
        with st.container(border=True):
            c1, c2 = st.columns([4, 1])
            with c1:
                preview = art['raw_content'][:140]
                if len(art['raw_content']) > 140:
                    preview += "…"
                st.markdown(
                    f'<div class="news-headline">{preview}</div>',
                    unsafe_allow_html=True,
                )
                st.caption(
                    f"{art['language'].title()} · "
                    f"{art['processed_at'][:16]}"
                )
            with c2:
                fn = art.get('fake_news_status')
                hs = art.get('hate_status')
                if fn == 'contradicted':
                    st.error("Contradicted")
                elif fn == 'suspicious':
                    st.warning("Potential fake")
                elif fn == 'supported':
                    st.success("Supported")
                if hs == 'severe':
                    st.error("Blocked")
                elif hs == 'offensive':
                    st.warning("Offensive")