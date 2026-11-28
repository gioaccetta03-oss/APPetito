# -*- coding: utf-8 -*-
"""A branded loading indicator: a gently rocking tomato + short text, instead
of Streamlit's generic spinner. Renders into its own st.empty() placeholder
so it disappears cleanly (not left behind in the page) once the slow part
is done.
"""
from contextlib import contextmanager

import streamlit as st

from frontend.theme import active_colors


@contextmanager
def tomato_spinner(text="Loading..."):
    colors = active_colors()
    dark = st.session_state.get("dark_mode", False)
    ink = "#eaeaea" if dark else colors["dark_text"]
    slot = st.empty()
    with slot.container():
        st.markdown(
            f"""
            <style>
            @keyframes apt-tomato-rock {{
                0%, 100% {{ transform: rotate(-10deg); }}
                50% {{ transform: rotate(10deg); }}
            }}
            .apt-tomato-spinner {{
                display: flex; align-items: center; justify-content: center;
                gap: 0.6rem; padding: 1.4rem 0; color: {ink}; font-size: 0.95rem;
            }}
            .apt-tomato-spinner .apt-tomato-emoji {{
                display: inline-block; font-size: 1.5rem; line-height: 1;
                animation: apt-tomato-rock 0.9s ease-in-out infinite;
            }}
            </style>
            <div class="apt-tomato-spinner">
                <span class="apt-tomato-emoji">🍅</span>
                <span>{text}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    try:
        yield
    finally:
        slot.empty()
