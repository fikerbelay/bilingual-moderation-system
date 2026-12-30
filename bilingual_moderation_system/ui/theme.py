"""Shared UI helpers: badges, verdict banners, source chips."""
import streamlit as st
import html


def load_css():
    try:
        with open('assets/style.css', 'r', encoding='utf-8') as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        pass


def verdict_banner(verdict, title, description):
    css = {
        'supported': 'verdict-supported',
        'suspicious': 'verdict-suspicious',
        'contradicted': 'verdict-contradicted',
        'blocked': 'verdict-blocked',
    }.get(verdict, 'verdict-suspicious')

    st.markdown(f"""
    <div class="verdict-banner {css}">
        <div class="verdict-label">{html.escape(title)}</div>
        <div class="verdict-desc">{html.escape(description)}</div>
    </div>
    """, unsafe_allow_html=True)


def source_chip(name):
    return f'<span class="source-chip">{html.escape(name)}</span>'


def section_label(text):
    st.markdown(
        f'<div style="font-size:0.72rem; text-transform:uppercase; '
        f'letter-spacing:0.08em; color:#8A97A8; margin-bottom:6px;">'
        f'{html.escape(text)}</div>',
        unsafe_allow_html=True,
    )


def page_header(title, subtitle=''):
    st.markdown(f"# {html.escape(title)}")
    if subtitle:
        st.markdown(
            f'<p style="color:#8A97A8; font-size:0.95rem; margin-top:-8px;">'
            f'{html.escape(subtitle)}</p>',
            unsafe_allow_html=True,
        )
    st.markdown('<hr style="border-color:#232D3A;">', unsafe_allow_html=True)

import re


def extract_flagged_words(reasons):
    """Pull highlightable words out of Prolog reason strings."""
    flagged = set()
    for r in (reasons or []):
        # Everything inside single or double quotes
        for m in re.finditer(r"['\"]([^'\"]+)['\"]", r):
            w = m.group(1).strip()
            if w and len(w) > 1 and not w.startswith('http'):
                flagged.add(w)
        # Words after specific keywords
        for pattern in (
            r'(?:censored|referenced|detected):\s+(\S+)',
        ):
            for m in re.finditer(pattern, r, re.IGNORECASE):
                w = m.group(1).strip('.,')
                if w and len(w) > 1:
                    flagged.add(w)
    return list(flagged)


def highlight_text(text, flagged_words):
    """Return HTML with flagged words wrapped in a highlight span."""
    if not text:
        return ''
    escaped = html.escape(text)
    if not flagged_words:
        return escaped

    words = sorted(set(w for w in flagged_words if w), key=len, reverse=True)
    for w in words:
        ew = html.escape(w)
        # Amharic (Ethiopic) — direct match. Latin — word boundaries.
        if any('\u1200' <= c <= '\u137F' for c in w):
            pattern = re.escape(ew)
        else:
            pattern = r'\b' + re.escape(ew) + r'\b'
        escaped = re.sub(
            pattern,
            r'<span class="highlight-flag">\g<0></span>',
            escaped,
            flags=re.IGNORECASE,
        )
    return escaped