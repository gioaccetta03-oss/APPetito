# -*- coding: utf-8 -*-
"""The fixed bottom navigation bar, mobile-app style.

Streamlit has no native bottom bar, so this builds one: a container given a
`key` (Streamlit renders that as a CSS class, `st-key-<key>`) pinned to the
bottom of the viewport via injected CSS, holding st.page_link items.

Call render_bottom_nav() once per page, from app.py, right after the active
page has run -- never from inside a page itself.
"""
import streamlit as st

from frontend.i18n import t

_ALL_ITEMS = [
    ("feed", "frontend/pages/feed.py", "📋", "nav_feed"),
    ("map", "frontend/pages/map.py", "🗺️", "nav_map"),
    ("messages", "frontend/pages/messages.py", "💬", "nav_messages"),
    ("profile", "frontend/pages/profile.py", "👤", "nav_profile"),
]

# Shown even before Seek/Offer has been chosen (Welcome screen).
_WELCOME_ONLY = {"messages", "profile"}

_CSS = """
<style>
.st-key-bottom_nav {
    position: fixed;
    left: 0;
    right: 0;
    bottom: 0;
    z-index: 999;
    background-color: var(--secondary-background-color, #fff3ee);
    border-top: 1px solid rgba(49, 51, 63, 0.15);
    padding: 0.3rem 0.5rem 0.1rem 0.5rem;
}
.st-key-bottom_nav [data-testid="stPageLink"] p {
    text-align: center;
    font-size: 0.85rem;
}
.block-container {
    padding-bottom: 5rem;
}
</style>
"""


def render_bottom_nav(mode):
    """`mode` is st.session_state.get("mode"): "active" shows all 4 tabs,
    anything else (Seek/Offer not chosen yet) shows only Messages + Profile."""
    items = _ALL_ITEMS if mode == "active" else [
        item for item in _ALL_ITEMS if item[0] in _WELCOME_ONLY
    ]

    st.markdown(_CSS, unsafe_allow_html=True)
    with st.container(key="bottom_nav"):
        columns = st.columns(len(items))
        for column, (_, path, icon, label_key) in zip(columns, items):
            with column:
                st.page_link(path, label=f"{icon} {t(label_key)}")
