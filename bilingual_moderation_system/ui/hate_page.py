"""Hate speech page with a scrollable result modal."""
import streamlit as st
from services import moderation_service as ms
from core.language_detector import detect_language
from ui.theme import (
    page_header, verdict_banner, section_label,
    extract_flagged_words, highlight_text,
)


@st.dialog("Hate speech report", width="large")
def _hate_modal(result):
    sev = result['severity']
    blocked = result.get('blocked', False)

    if blocked or sev == 'severe':
        verdict_banner(
            'blocked',
            'Content blocked',
            'This text contains severe targeted hate speech. '
            'It cannot be displayed, shared, or reposted.',
        )
        section_label("Triggered rules")
        for r in result['reasons']:
            st.markdown(f"- {r}")
        return

    if sev == 'clean':
        verdict_banner(
            'supported',
            'No flagged content',
            'No offensive terms from the current lexicon were detected.',
        )
        section_label("Text")
        st.code(result['original_text'], language=None)
        return

    # Offensive — masked text shown, original hidden behind consent
    verdict_banner(
        'suspicious',
        'Offensive language detected and masked',
        'Offensive terms have been replaced with ***. '
        'Use the button below to view the original if needed.',
    )

    section_label("Masked version")
    st.code(result['masked_text'], language=None)

    # Toggle to show original
    if st.button("Show clean/original version",
                 key=f"hate_show_orig_{result.get('article_id', 0)}"):
        st.session_state[f"hate_show_{result.get('article_id', 0)}"] = True
        st.rerun()

    if st.session_state.get(f"hate_show_{result.get('article_id', 0)}"):
        section_label("Original (unmasked)")
        st.code(result['original_text'], language=None)

    section_label("Explanation")
    for r in result['reasons']:
        st.markdown(f"- {r}")

    c1, c2, c3 = st.columns(3)
    c1.metric("Offensive terms", result.get('offensive_count', 0))
    c2.metric("Total tokens", result.get('total_tokens', 0))
    c3.metric("Density", f"{result.get('density', 0):.0%}")

def render():
    page_header(
        "Hate speech check",
        "Masks individual slurs and blocks content that targets a protected "
        "group with dehumanising language.",
    )

    if 'pending_hate_text' in st.session_state:
        st.session_state['hate_text'] = st.session_state.pop(
            'pending_hate_text')
    if 'hate_text' not in st.session_state:
        st.session_state['hate_text'] = ''

    with st.container(border=True):
        with st.form("hate_form"):
            text = st.text_area(
                "Text to analyse",
                height=160,
                key="hate_text",
                placeholder="Paste English or Amharic text...",
            )
            c1, c2 = st.columns([1, 1])
            lang_override = c1.selectbox(
                "Language", ["Auto-detect", "english", "amharic"]
            )
            submitted = c2.form_submit_button(
                "Analyse", type="primary", use_container_width=True
            )

    if not submitted:
        return

    if not text.strip():
        st.error("Enter some text.")
        return

    lang = (lang_override if lang_override != "Auto-detect"
            else detect_language(text))
    if lang == 'unknown':
        lang = 'english'

    with st.spinner("Analysing with SWI-Prolog..."):
        try:
            result = ms.check_hate_speech(text, lang)
        except Exception as e:
            st.error(f"Analysis failed: {e}")
            return

    _hate_modal(result)