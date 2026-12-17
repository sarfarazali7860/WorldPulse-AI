"""Sidebar: brand, navigation, filters, refresh and status."""
from pathlib import Path

import streamlit as st

from config import CATEGORIES, COUNTRIES, TAGLINE

PAGES = {"Overview": "🏠", "Latest News": "📰", "AI Briefing": "✨", "Fact Check": "🔎",
         "Trending Topics": "📈", "Saved Articles": "🔖", "About Project": "ℹ️"}
LOGO = Path(__file__).resolve().parent.parent / "assets" / "logo.png"


def go_to(page, **state):
    """Button callback: change page (and optionally preselect an article)."""
    st.session_state["page"] = page
    st.session_state.update(state)


def render_sidebar(gemini, has_gnews, on_refresh):
    with st.sidebar:
        if LOGO.exists():
            st.image(str(LOGO), width=64)
        st.markdown("## WorldPulse AI")
        st.caption(TAGLINE)
        st.radio("Navigation", list(PAGES), key="page", label_visibility="collapsed",
                 format_func=lambda p: f"{PAGES[p]}  {p}")
        st.divider()
        country = st.selectbox("Country", list(COUNTRIES), key="country")
        category = st.selectbox("News category", CATEGORIES, key="category")
        st.button("🔄 Refresh news", on_click=on_refresh, width="stretch")
        st.divider()
        st.caption("APPLICATION STATUS")
        st.markdown(f"{'🟢' if gemini.available else '🟠'} Gemini: "
                    f"{'key configured' if gemini.available else 'no key (fallback mode)'}")
        st.markdown(f"{'🟢' if has_gnews else '🟠'} GNews: "
                    f"{'key configured' if has_gnews else 'no key (RSS only)'}")
        if gemini.available:
            st.caption(f"Model: {gemini.model}")
    return category, COUNTRIES[country]
