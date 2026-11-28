# -*- coding: utf-8 -*-
"""One header used on every page: an optional round back button, the page
title in the display font, the user's avatar (opens their own profile) and a
settings gear that is always there.

Buttons can only carry a plain-text label, so the icons are painted on with
CSS (SVG from frontend/icons.py) and the avatar is a round button labelled
with the user's initial, or showing their photo as a background.
"""
from html import escape

import streamlit as st

from frontend import icons, photos
from frontend.theme import FONT_DISPLAY, active_colors


def _css(user, mode, on_dark):
    colors = active_colors()
    dark = st.session_state.get("dark_mode", False)
    surface = "#2b2b2b" if dark else colors["white"]
    ink = "#eaeaea" if dark else colors["dark_text"]
    avatar_bg = colors["tomato"] if mode == "offer" else colors["leaf"]
    ring = "none"
    if on_dark:  # sitting on the welcome screen's coloured half
        surface, ink = "rgba(255,255,255,0.22)", "#FFFFFF"
        avatar_bg, ring = "rgba(255,255,255,0.22)", f"2px solid {colors['white']}"

    photo_css, avatar_ink = "", "#FFFFFF"
    photo_url = (user or {}).get("photo_url") or ""
    # generated placeholders are not "real photos" -- see avatar.py
    if photos.is_real_photo(photo_url):
        src = photos.image_src(photo_url, photos.FALLBACK_AVATAR)
        photo_css = f'background-image: url("{src}") !important; background-size: cover !important;'
        avatar_ink = "transparent"

    return f"""
    <style>
    .st-key-appheader {{ flex-wrap: nowrap !important; min-height: 2.9rem; }}
    .st-key-appheader [data-testid="stElementContainer"] {{ width: auto !important; }}
    .st-key-hdr_back, .st-key-hdr_avatar, .st-key-hdr_settings {{
        flex: 0 0 2.7rem !important; width: 2.7rem !important; min-width: 2.7rem !important;
    }}
    /* each keyed container sits in a layout wrapper: size that one too */
    .st-key-appheader > div {{ flex: 0 0 auto !important; width: auto !important; }}
    .st-key-appheader > div:has(> .st-key-hdr_title) {{ flex: 1 1 0 !important; min-width: 0 !important; }}
    .st-key-hdr_title, .st-key-hdr_title [data-testid="stElementContainer"] {{ width: 100% !important; }}
    .st-key-appheader button {{
        width: 2.7rem !important; height: 2.7rem !important; min-height: 2.7rem !important;
        padding: 0 !important; border-radius: 999px !important; border: none !important;
        box-shadow: 0 2px 8px rgba(43,32,28,0.08);
    }}
    .st-key-hdr_back button, .st-key-hdr_settings button {{
        background-color: {surface} !important; position: relative;
    }}
    .st-key-hdr_back button p, .st-key-hdr_settings button p {{ font-size: 0 !important; }}
    .st-key-hdr_back button::after, .st-key-hdr_settings button::after {{
        content: ""; position: absolute; inset: 0; margin: auto;
        width: 1.35rem; height: 1.35rem; background-color: {ink};
    }}
    .st-key-hdr_back button::after {{
        -webkit-mask: url("{icons.data_uri('chevron_left', stroke_width=2.5)}") center / contain no-repeat;
        mask: url("{icons.data_uri('chevron_left', stroke_width=2.5)}") center / contain no-repeat;
    }}
    .st-key-hdr_settings button::after {{
        -webkit-mask: url("{icons.data_uri('settings')}") center / contain no-repeat;
        mask: url("{icons.data_uri('settings')}") center / contain no-repeat;
    }}
    .st-key-hdr_avatar button {{
        background-color: {avatar_bg} !important; border: {ring} !important; {photo_css}
    }}
    .st-key-appheader .st-key-hdr_avatar button p {{
        color: {avatar_ink} !important; font-family: {FONT_DISPLAY} !important;
        font-weight: 700 !important; font-size: 1.1rem !important;
    }}
    </style>
    """


def header(title, back_to=None, user=None, show_avatar=True, center_title=False,
           mode=None, on_dark=False, size="1.55rem", title_widget=None):
    """`mode` ("seek"/"offer") picks the avatar colour and defaults to the
    session's current mode. `center_title` is the profile layout."""
    mode = mode or st.session_state.get("mode")
    st.markdown(_css(user, mode, on_dark), unsafe_allow_html=True)

    with st.container(key="appheader", horizontal=True, vertical_alignment="center", gap="small"):
        if back_to:
            with st.container(key="hdr_back"):
                if st.button("‹", key="header_back_btn", help="Back"):
                    if callable(back_to):  # e.g. navigation_history.go_back
                        back_to()
                    else:
                        st.switch_page(back_to)
        elif center_title:
            # an empty slot as wide as the gear keeps the title truly centred
            with st.container(key="hdr_back"):
                st.empty()

        with st.container(key="hdr_title"):
            if title_widget:
                title_widget()
            else:
                align = "center" if center_title else "left"
                color = "color:#FFFFFF !important;" if on_dark else ""
                st.markdown(
                    f'<div style="font-family:{FONT_DISPLAY};font-weight:700;font-size:{size};'
                    f'line-height:1.15;text-align:{align};{color}">{escape(str(title))}</div>',
                    unsafe_allow_html=True,
                )

        if show_avatar and user:
            with st.container(key="hdr_avatar"):
                initial = (user.get("name") or "?")[:1].upper()
                if st.button(initial, key="header_avatar_btn", help="My profile"):
                    st.switch_page("frontend/pages/profile.py")

        with st.container(key="hdr_settings"):
            if st.button("⚙️", key="header_settings_btn", help="Settings"):
                st.switch_page("frontend/pages/settings.py")
