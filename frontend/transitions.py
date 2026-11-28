# -*- coding: utf-8 -*-
"""A one-shot slide-in for the screen that opens right after picking
Seek/Offer on Welcome. The direction is stashed in session_state by the
page that navigates away; play_once() consumes it (pop, not get) so it only
plays on the render that follows that specific navigation, never again on a
later rerun of the same page (a filter, a button, anything else)."""
import streamlit as st

_KEY = "nav_slide_direction"


def set_direction(direction):
    """Call right before switching to the next page. `direction` is
    "left" or "right" -- which side the new screen slides in from."""
    st.session_state[_KEY] = direction


def play_once():
    """Call once near the top of a page that can be a slide-in's target.
    Does nothing (no animation, no leftover state) unless a direction was
    just set for this exact navigation."""
    direction = st.session_state.pop(_KEY, None)
    if direction not in ("left", "right"):
        return
    offset = "-2.5rem" if direction == "left" else "2.5rem"
    st.markdown(
        f"""
        <style>
        @keyframes apt-slide-in {{
            from {{ opacity: 0; transform: translateX({offset}); }}
            to {{ opacity: 1; transform: translateX(0); }}
        }}
        .stApp [data-testid="stMainBlockContainer"] {{
            animation: apt-slide-in 0.3s ease-out;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
