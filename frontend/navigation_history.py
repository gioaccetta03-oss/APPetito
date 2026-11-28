# -*- coding: utf-8 -*-
"""A small history of the screens visited, so the back arrow on Profile,
Settings and offer details returns to the previous one.

app.py calls record() once per run, whatever opened the page (bottom bar,
avatar, a name in the chat or a review...). Opening the screen on top of the
history counts as going back to it.
"""
import streamlit as st

_STACK = "nav_stack"      # screens behind the current one, oldest first
_CURRENT = "nav_current"
MAX_DEPTH = 20


def _entry(url_path):
    """(page, whose profile): two students' profiles are two screens."""
    viewed = st.session_state.get("viewed_user_id") if url_path == "public_profile" else None
    return (url_path, viewed)


def record(url_path):
    """Call once per run, from app.py, before the page runs."""
    if url_path == "home":  # logged out: forget everything
        st.session_state.pop(_STACK, None)
        st.session_state.pop(_CURRENT, None)
        return
    entry = _entry(url_path)
    # your own "public" profile only redirects to Profile: it isn't a screen
    if url_path == "public_profile" and str(entry[1]) == str(st.session_state.get("user_id")):
        return

    current = st.session_state.get(_CURRENT)
    if entry == current:
        return
    stack = st.session_state.setdefault(_STACK, [])
    if stack and stack[-1] == entry:
        stack.pop()
    elif current:
        stack.append(current)
        del stack[:-MAX_DEPTH]
    st.session_state[_CURRENT] = entry


def _previous():
    stack = st.session_state.get(_STACK) or []
    if stack:
        return stack[-1]
    fallback = {"seek": "feed", "offer": "offer"}.get(st.session_state.get("mode"), "welcome")
    return (fallback, None)


def back_page():
    """The page file the back arrow of the current screen should open."""
    return f"frontend/pages/{_previous()[0]}.py"


def go_back():
    """What the back arrow does: reopen the previous screen."""
    url_path, viewed = _previous()
    if viewed is not None:
        st.session_state["viewed_user_id"] = viewed
    st.switch_page(f"frontend/pages/{url_path}.py")
