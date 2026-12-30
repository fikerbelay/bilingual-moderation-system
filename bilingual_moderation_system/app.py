"""Entry point — clean sidebar navigation, with redirect support."""
import streamlit as st
from database.db import initialize_database
from services import prolog_bridge
from services import moderation_service as ms
from ui.theme import load_css
from ui import (
    dashboard_page, verify_page, hate_page,
    history_page, news_page, settings_page,
)


@st.cache_resource
def bootstrap():
    initialize_database()
    prolog_bridge.init_prolog()
    ms.sync_facts_to_prolog()
    return True


def main():
    st.set_page_config(
        page_title="Bilingual Moderation",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    bootstrap()
    load_css()

    # Handle pending redirect from any page's buttons
    if 'navigate_to' in st.session_state:
        st.session_state['nav'] = st.session_state.pop('navigate_to')

    # ---------- Sidebar brand ----------
    st.sidebar.markdown("""
    <div style="padding:20px 6px 18px 6px;
                border-bottom:1px solid #232D3A; margin-bottom:14px;">
        <div style="font-family:Georgia,serif; font-size:1.25rem;
                    font-weight:600; color:#E6EAF0;">
            Moderation Desk
        </div>
        <div style="font-size:0.72rem; color:#8A97A8; margin-top:3px;
                    letter-spacing:0.04em;">
            ENGLISH · አማርኛ
        </div>
    </div>
    """, unsafe_allow_html=True)

    pages = {
        "Dashboard": dashboard_page.render,
        "Verify a story": verify_page.render,
        "Hate speech": hate_page.render,
        "History": history_page.render,
        "News desk": news_page.render,
        "Settings": settings_page.render,
    }

    choice = st.sidebar.radio(
        "Navigation",
        list(pages.keys()),
        key="nav",
        label_visibility="collapsed",
    )

    st.sidebar.markdown("""
    <div style="position:fixed; bottom:16px; padding:0 6px;
                font-size:0.7rem; color:#5C6877;">
        SWI-Prolog · Python · SQLite
    </div>
    """, unsafe_allow_html=True)

    pages[choice]()


if __name__ == "__main__":
    main()