# -*- coding: utf-8 -*-
"""Remembers which page each page was opened from, so a back button returns
there instead of to a fixed screen."""
import streamlit as st

# pages you go "into": their back button should return to where you came from
_DETAIL_PAGES = {"public_profile", "post_detail"}


def record(url_path):
    """Call once per run, from app.py."""
    last = st.session_state.get("nav_current")
    if url_path != last:
        origins = st.session_state.setdefault("nav_origins", {})
        # coming back from a deeper detail page keeps the original origin
        if url_path in _DETAIL_PAGES and last and origins.get(last) != url_path:
            origins[url_path] = last
        st.session_state["nav_current"] = url_path


def back_page(url_path):
    """The page file the back button of `url_path` should open."""
    origin = st.session_state.get("nav_origins", {}).get(url_path)
    if not origin or origin in ("home", "settings"):
        origin = "feed" if st.session_state.get("mode") == "seek" else "welcome"
    return f"frontend/pages/{origin}.py"
