# -*- coding: utf-8 -*-
"""Design tokens, all in one place, and the global CSS injector.

Call inject_global_css() exactly once per page (from app.py). Everything
else -- colours, fonts, radii -- is read from here, never hardcoded again
in a page or component.
"""
import streamlit as st

# --- colours (sampled from design/mockups) ----------------------------------
COLORS = {
    "tomato": "#D9473D",       # Offer side, food
    "leaf": "#4F8A3E",         # Seek side, meals
    "cream": "#FFF6EC",        # background
    "white": "#FFFFFF",        # cards
    "dark_text": "#2B201C",
    "muted_text": "#7A6A62",
    "pale_green": "#E4EEDD",   # meal tag background
    "pale_red": "#F8E1DC",     # food tag background
    "pale_yellow": "#F2E6C9",
    "star_gold": "#E9A23B",
    "blue": "#3B7BD9",         # user location dot
}

# Colour-blind-safe swap for the hard red/green pair (Settings -> Theme).
# Meals/food are still always distinguished by icon + text, with or without
# this toggle -- this only changes which colours carry that same meaning.
COLORBLIND_COLORS = {
    "tomato": "#E69F00",  # orange, replaces red (Offer/food)
    "leaf": "#0072B2",    # blue, replaces green (Seek/meals)
    "pale_green": "#DDEBF5",
    "pale_red": "#FBEFD5",
}

# Used for avatar circles (users.avatar_color), cycling if more are needed.
AVATAR_PALETTE = ["#D9473D", "#3B7BD9", "#E9A23B", "#8B5FBF", "#4F8A3E"]

FONT_DISPLAY = "'Fredoka', sans-serif"   # logo, titles, card titles
FONT_BODY = "'Inter', sans-serif"        # everything else

RADIUS_CARD = "24px"
RADIUS_PILL = "999px"

# Max width of the phone-style centred column, used both for the main
# content and the bottom nav bar so they line up on a wide desktop screen.
PHONE_WIDTH = "440px"


def active_colors():
    """The red/green pair currently in effect, swapped for colour-blind mode."""
    colors = dict(COLORS)
    if st.session_state.get("colorblind_theme"):
        colors.update(COLORBLIND_COLORS)
    return colors


def inject_global_css():
    """Call once per run, from app.py, before the active page runs (so that
    pages ending in st.stop() are still styled)."""
    colors = active_colors()
    dark = st.session_state.get("dark_mode", False)

    bg = "#1e1e1e" if dark else colors["cream"]
    card_bg = "#2b2b2b" if dark else colors["white"]
    text = "#eaeaea" if dark else colors["dark_text"]

    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Fredoka:wght@500;700&family=Inter:wght@400;500;600&display=swap');

        html, body, .stApp, .stApp p, .stApp button, .stApp input,
        .stApp textarea, .stApp label, .stApp li,
        .stApp [data-testid="stMarkdownContainer"] div {{
            font-family: {FONT_BODY};
        }}
        h1, h2, h3, .appetito-display {{
            font-family: {FONT_DISPLAY} !important;
            font-weight: 700 !important;
        }}

        .stApp {{
            background-color: {bg} !important;
        }}
        .stApp, .stApp p, .stApp span, .stApp label, .stApp div {{
            color: {text};
        }}

        /* hide Streamlit's own chrome -- this is a mobile-style app, not a data tool */
        #MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] {{
            visibility: hidden;
            height: 0;
        }}
        [data-testid="stHeader"] {{
            display: none;
        }}
        /* style-only markdown blocks must not add vertical gaps */
        [data-testid="stElementContainer"]:has([data-testid="stMarkdownContainer"] > style:only-child) {{
            display: none;
        }}
        /* Streamlit stacks columns below 640px. This is a phone layout at
           every width, so rows stay rows on a real phone too. */
        .stApp [data-testid="stHorizontalBlock"] {{
            flex-wrap: nowrap;
        }}
        .stApp [data-testid="stColumn"] {{
            min-width: 0 !important;
        }}
        [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] {{
            display: none;
        }}

        /* Streamlit pulls every markdown block up by 1rem to cancel a paragraph
           margin; blocks made of our own divs have none, so they got squeezed */
        .stApp [data-testid="stMarkdownContainer"]:has(> div:last-child) {{
            margin-bottom: 0 !important;
        }}

        /* phone-style centred column */
        .block-container {{
            max-width: {PHONE_WIDTH};
            margin: 0 auto;
            padding-top: 1rem;
            padding-bottom: 6.5rem;
        }}

        /* every bordered st.container() is a "card" in this design */
        [data-testid="stVerticalBlockBorderWrapper"] > div {{
            border-radius: {RADIUS_CARD} !important;
            background-color: {card_bg} !important;
            box-shadow: 0 2px 10px rgba(43, 32, 28, 0.08);
            border: none !important;
        }}

        /* pill-shaped buttons everywhere */
        .stButton > button, .stLinkButton > a, .stDownloadButton > button {{
            border-radius: {RADIUS_PILL} !important;
            font-weight: 600;
            padding: 0.5rem 1.2rem;
        }}
        .stButton > button[kind="primary"] {{
            background-color: {colors['leaf']} !important;
            border-color: {colors['leaf']} !important;
        }}
        .stApp .stButton > button[kind="primary"] p {{
            color: {colors['white']} !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
