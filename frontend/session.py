# -*- coding: utf-8 -*-
"""Who is 'logged in' right now.

Demo mode: there is exactly one real account (DEMO_USER_ID). The Home page's
"Log in" button just sets the session to that id -- no password, no real
verification. Every other page reads/writes the same session_state key
through the functions below, so swapping in real student-email verification
later only means changing log_in() in this one file.
"""
import streamlit as st

from backend import queries

_SESSION_KEY = "user_id"

DEMO_USER_ID = "1"

# A made-up value that only fills the login screen's password box (shown as
# dots). It protects nothing and is never checked -- never put a real one here.
DEMO_LOGIN_PASSWORD = "demo-giulia"


def get_current_user_id():
    return st.session_state.get(_SESSION_KEY)


def set_current_user_id(user_id):
    st.session_state[_SESSION_KEY] = user_id


def get_current_user():
    user_id = get_current_user_id()
    return queries.get_user(user_id) if user_id else None


def log_in():
    """Demo login: always signs in as the one demo account."""
    set_current_user_id(DEMO_USER_ID)


def log_out():
    """Clears the session. The next login starts fresh (back to Welcome)."""
    st.session_state.pop(_SESSION_KEY, None)
    st.session_state.pop("mode", None)


def require_login():
    """Call at the top of any page that needs a logged-in user."""
    if get_current_user_id() is None:
        st.info("Please log in from the Home page first.")
        st.stop()
