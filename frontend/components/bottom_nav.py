# -*- coding: utf-8 -*-
"""The fixed bottom navigation bar, mobile-app style.

Streamlit has no native bottom bar, so this builds one: a container given a
`key` (Streamlit renders that as a CSS class, `st-key-<key>`) pinned to the
bottom of the viewport, centred on the phone-width column, holding
st.page_link items. Each item's outline icon is an SVG from frontend/icons.py
painted with a CSS mask, so it takes the same colour as the label.

Call render_bottom_nav() once per run, from app.py -- never from inside a page.
"""
import streamlit as st

from backend import queries
from frontend import icons
from frontend.i18n import t
from frontend.theme import PHONE_WIDTH, active_colors

# (key, path, url_path, label_key) -- url_path must match what app.py gave
# that st.Page(), so we can tell which tab is the current page. `key` is also
# the icon name (except Messages).
_SEEK_ITEMS = [
    ("feed", "frontend/pages/feed.py", "feed", "nav_feed"),
    ("map", "frontend/pages/map.py", "map", "nav_map"),
    ("message", "frontend/pages/messages.py", "messages", "nav_messages"),
    ("profile", "frontend/pages/profile.py", "profile", "nav_profile"),
]
_WELCOME_OFFER_ITEMS = _SEEK_ITEMS[2:]


def _base_css(colors):
    dark = st.session_state.get("dark_mode", False)
    surface = "#2b2b2b" if dark else colors["white"]
    return f"""
    .st-key-bottom_nav {{
        position: fixed;
        bottom: 0;
        left: 50%;
        transform: translateX(-50%);
        width: 100% !important;
        max-width: {PHONE_WIDTH};
        z-index: 999990;
        background-color: {surface};
        border-top: 1px solid rgba(43, 32, 28, 0.10);
        padding: 0.45rem 0.5rem calc(0.45rem + env(safe-area-inset-bottom, 0px)) 0.5rem;
    }}
    .st-key-bottom_nav [data-testid="stElementContainer"],
    .st-key-bottom_nav [data-testid="stPageLink"] {{ width: 100% !important; }}
    .st-key-bottom_nav [data-testid="stPageLink"] a {{
        display: flex; flex-direction: column; align-items: center; justify-content: center;
        gap: 0.15rem; width: 100%; background: transparent !important; padding: 0.1rem 0;
    }}
    .st-key-bottom_nav [data-testid="stPageLink"] a::before {{
        content: ""; width: 1.4rem; height: 1.4rem;
    }}
    .st-key-bottom_nav [data-testid="stPageLink"] p {{
        text-align: center; font-size: 0.74rem !important; font-weight: 600; line-height: 1.2;
        white-space: nowrap;
    }}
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
    colors = active_colors()
    items = _SEEK_ITEMS if mode == "seek" else _WELCOME_OFFER_ITEMS
    active_color = colors["tomato"] if mode == "offer" else colors["leaf"]

    css = ["<style>", _base_css(colors)]
    for key, _path, url_path, _label_key in items:
        color = active_color if url_path == current_url_path else colors["muted_text"]
        mask = f'url("{icons.data_uri(key)}") center / contain no-repeat'
        link = f'.st-key-navitem_{key} [data-testid="stPageLink"] a'
        css.append(f"{link}::before {{ background-color: {color}; -webkit-mask: {mask}; mask: {mask}; }}")
        css.append(f".stApp {link} p {{ color: {color} !important; }}")
    if user_id and _unread_total(user_id):
        css.append(
            ".st-key-navitem_message { position: relative; }"
            '.st-key-navitem_message::after { content: ""; position: absolute; top: 0; '
            "left: calc(50% + 0.55rem); width: 0.55rem; height: 0.55rem; border-radius: 50%; "
            f"background: {colors['leaf']}; border: 2px solid {colors['white']}; }}"
        )
    css.append("</style>")
    st.markdown("".join(css), unsafe_allow_html=True)

    with st.container(key="bottom_nav"):
        columns = st.columns(len(items))
        for column, (key, path, _url_path, label_key) in zip(columns, items):
            with column:
                with st.container(key=f"navitem_{key}"):
                    st.page_link(path, label=t(label_key))
