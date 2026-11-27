# -*- coding: utf-8 -*-
"""Who is 'logged in' right now.

Demo mode: the user just picks themselves from a list on the Home page.
Every other page reads/writes the same session_state key through the
functions below, so swapping in real student-email verification later only
means changing this one file.
"""
import streamlit as st

from backend import queries

_SESSION_KEY = "user_id"


def get_current_user_id():
    return st.session_state.get(_SESSION_KEY)


def set_current_user_id(user_id):
    st.session_state[_SESSION_KEY] = user_id


def get_current_user():
    user_id = get_current_user_id()
    return queries.get_user(user_id) if user_id else None


def require_login():
    """Call at the top of any page that needs a logged-in user."""
    if get_current_user_id() is None:
        st.info("Please log in from the Home page first.")
        st.stop()
