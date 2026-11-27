# -*- coding: utf-8 -*-
"""Theme CSS injection: a colour-blind-safe palette (Okabe-Ito) and a
best-effort light/dark toggle layered on top of Streamlit's own theme.

Limitation: this only overrides the CSS our own components use (buttons,
the bottom nav). Some native Streamlit chrome (the top-right ⋮ menu, some
built-in widgets) keeps following Streamlit's own theme setting -- for a
guaranteed full dark mode, use that menu's own theme picker alongside this
toggle. We say so in Settings rather than claim more than CSS can do.
"""
import streamlit as st

# Okabe-Ito: a colour-blind safe palette (blue/orange instead of red/green).
OKABE_ITO_PRIMARY = "#E69F00"
OKABE_ITO_ACCENT = "#0072B2"

_COLORBLIND_CSS = f"""
<style>
.stButton > button[kind="primary"] {{
    background-color: {OKABE_ITO_PRIMARY} !important;
    border-color: {OKABE_ITO_PRIMARY} !important;
}}
[data-testid="stSliderThumbValue"], .stSlider [role="slider"] {{
    background-color: {OKABE_ITO_ACCENT} !important;
}}
</style>
"""

_DARK_CSS = """
<style>
.stApp, [data-testid="stSidebar"] { background-color: #1e1e1e !important; color: #eaeaea !important; }
.st-key-bottom_nav { background-color: #2b2b2b !important; border-top-color: #444 !important; }
.stApp p, .stApp span, .stApp label, .stApp h1, .stApp h2, .stApp h3 { color: #eaeaea !important; }
</style>
"""


def render_theme_css():
    """Call once per page, from app.py, after the active page has run."""
    if st.session_state.get("colorblind_theme"):
        st.markdown(_COLORBLIND_CSS, unsafe_allow_html=True)
    if st.session_state.get("dark_mode"):
        st.markdown(_DARK_CSS, unsafe_allow_html=True)
