# -*- coding: utf-8 -*-
"""The fixed bottom navigation bar, mobile-app style.

Streamlit has no native bottom bar, so this builds one: a container given a
`key` (Streamlit renders that as a CSS class, `st-key-<key>`) pinned to the
bottom of the viewport (and centred to the phone-width column, see
frontend/theme.py) via injected CSS, holding st.page_link items.

Call render_bottom_nav() once per page, from app.py, right after the active
page has run -- never from inside a page itself.
"""
import streamlit as st

from backend import queries
from frontend.i18n import t
from frontend.theme import active_colors

# (key, path, url_path, icon, label_key) -- url_path must match what app.py
# gave that st.Page(), so we can tell which tab is the current page.
_SEEK_ITEMS = [
    ("feed", "frontend/pages/feed.py", "feed", "\U0001f4cb", "nav_feed"),
    ("map", "frontend/pages/map.py", "map", "\U0001f5fa️", "nav_map"),
    ("messages", "frontend/pages/messages.py", "messages", "\U0001f4ac", "nav_messages"),
    ("profile", "frontend/pages/profile.py", "profile", "\U0001f464", "nav_profile"),
]
_WELCOME_OFFER_ITEMS = [
    ("messages", "frontend/pages/messages.py", "messages", "\U0001f4ac", "nav_messages"),
    ("profile", "frontend/pages/profile.py", "profile", "\U0001f464", "nav_profile"),
]

_BASE_CSS = """
<style>
.st-key-bottom_nav {
    position: fixed;
    left: 0;
    right: 0;
    bottom: 0;
    z-index: 999;
    background-color: #fff;
    border-top: 1px solid rgba(49, 51, 63, 0.12);
    padding: 0.3rem 0.5rem 0.1rem 0.5rem;
}
.st-key-bottom_nav [data-testid="stPageLink"] p {
    text-align: center;
    font-size: 0.78rem;
    font-weight: 600;
}
"""


def _unread_total(user_id):
    total = 0
    for conversation in queries.get_conversations_for_user(user_id):
        total += queries.get_unread_count(conversation["id"], user_id)
    return total


def render_bottom_nav(mode, current_url_path, user_id=None):
    """`mode` ("seek"/"offer"/None) picks which tabs show and their active
    colour. `current_url_path` (the running st.Page's url_path) picks which
    one is highlighted."""
    items = _SEEK_ITEMS if mode == "seek" else _WELCOME_OFFER_ITEMS
    active_color = active_colors()["leaf"] if mode == "seek" else active_colors()["tomato"]
    muted = "#7A6A62"

    css = [_BASE_CSS]
    for key, _path, url_path, _icon, _label_key in items:
        color = active_color if url_path == current_url_path else muted
        css.append(f'.st-key-navitem_{key} [data-testid="stPageLink"] p {{ color: {color} !important; }}')
    unread = _unread_total(user_id) if user_id else 0
    if unread:
        css.append(
            '.st-key-navitem_messages { position: relative; }'
            '.st-key-navitem_messages::after { content: ""; position: absolute; top: 2px; right: 38%; '
            f'width: 8px; height: 8px; border-radius: 50%; background: {active_colors()["leaf"]}; }}'
        )
    css.append("</style>")
    st.markdown("".join(css), unsafe_allow_html=True)

    with st.container(key="bottom_nav"):
        columns = st.columns(len(items))
        for column, (key, path, _url_path, icon_char, label_key) in zip(columns, items):
            with column:
                with st.container(key=f"navitem_{key}"):
                    st.page_link(path, label=f"{icon_char} {t(label_key)}")
