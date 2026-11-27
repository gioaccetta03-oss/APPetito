# -*- coding: utf-8 -*-
"""One header used on every page: an optional round back button, the page
title in the display font, and -- when `user` is passed -- their avatar and
a settings gear that's always available.

The avatar is decorative (not a button): Streamlit buttons can only show a
plain-text label, so a clickable per-user avatar circle isn't possible
without a much more fragile HTML-overlay trick. The bottom nav's own
Profile tab already covers "go to my profile" everywhere this header
appears, so nothing is actually lost -- see CLAUDE.md.
"""
import streamlit as st

from frontend.components.avatar import avatar_html

_CSS = """
<style>
.st-key-header_back button, .st-key-header_settings button {
    background-color: var(--appetito-cream, #FFF6EC) !important;
    color: inherit !important;
    border: none !important;
    border-radius: 999px !important;
    width: 2.6rem;
    height: 2.6rem;
    padding: 0 !important;
}
</style>
"""


def header(title, back_to=None, user=None, show_settings=True):
    st.markdown(_CSS, unsafe_allow_html=True)
    col_back, col_title, col_right = st.columns([1, 5, 2], vertical_alignment="center")

    with col_back:
        if back_to:
            with st.container(key="header_back"):
                if st.button("←", help="Back"):
                    st.switch_page(back_to)

    with col_title:
        st.markdown(
            f'<div style="font-family:\'Fredoka\',sans-serif;font-weight:700;'
            f'font-size:1.6rem;line-height:1.1;">{title}</div>',
            unsafe_allow_html=True,
        )

    with col_right:
        if user is not None:
            inner_avatar, inner_settings = st.columns(2, vertical_alignment="center")
            with inner_avatar:
                st.markdown(avatar_html(user, size=36), unsafe_allow_html=True)
            with inner_settings:
                if show_settings:
                    with st.container(key="header_settings"):
                        if st.button("⚙️", help="Settings"):
                            st.switch_page("frontend/pages/settings.py")
