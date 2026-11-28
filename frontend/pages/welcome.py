# -*- coding: utf-8 -*-
"""Welcome: a full-bleed red (Offer) / green (Seek) split screen.

The Food/Meal choice no longer lives here -- it happens inside each mode
(Feed's category pills for Seek, the two big cards on Offer's home for
Offer). Reachable again any time via the "switch Seek/Offer" link shown on
Feed/Map.
"""
import streamlit as st

from frontend import session, transitions
from frontend.components.header import header
from frontend.i18n import t
from frontend import icons
from frontend.icons import tomato_icon
from frontend.theme import FONT_DISPLAY, active_colors

session.require_login()
user = session.get_current_user()
colors = active_colors()

st.markdown(
    f"""
    <style>
    /* full-bleed: this screen owns the whole phone column down to the bar */
    .stApp .block-container {{ padding: 0 0 3.1rem 0 !important; }}
    .stApp [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] {{ gap: 0 !important; }}
    .st-key-welcome_offer_half, .st-key-welcome_seek_half {{
        min-height: max(20rem, calc(50dvh - 1.55rem)); flex: 0 0 auto !important;
        padding: 1.4rem 1.8rem; gap: 0.6rem !important; flex-wrap: nowrap !important;
        flex-shrink: 0 !important;
    }}
    .st-key-welcome_offer_half {{ background: {colors['tomato']}; }}
    .st-key-welcome_seek_half {{ background: {colors['leaf']}; justify-content: center !important; }}
    .st-key-welcome_offer_half *, .st-key-welcome_seek_half * {{ color: white !important; }}
    .st-key-welcome_offer_half > div:has(> .st-key-welcome_offer_spacer) {{ flex: 1 1 0 !important; }}
    .st-key-welcome_offer_bottom {{ padding-bottom: 2.6rem; gap: 0.6rem !important; flex: 0 0 auto !important; }}
    .st-key-welcome_arrow_offer button, .st-key-welcome_arrow_seek button {{
        background: rgba(255,255,255,0.18) !important;
        border: none !important; border-radius: 999px !important;
        width: 3.6rem !important; height: 3.6rem !important; min-height: 3.6rem !important;
        padding: 0 !important; box-shadow: 0 2px 10px rgba(0,0,0,0.12); position: relative;
        transition: transform 0.15s ease-out, background 0.15s ease-out;
    }}
    .st-key-welcome_arrow_offer button:hover, .st-key-welcome_arrow_seek button:hover {{
        background: rgba(255,255,255,0.3) !important; transform: scale(1.08);
    }}
    .st-key-welcome_arrow_offer button p, .st-key-welcome_arrow_seek button p {{
        font-size: 0 !important; line-height: 1;
    }}
    .st-key-welcome_arrow_offer button::after, .st-key-welcome_arrow_seek button::after {{
        content: ""; position: absolute; inset: 0; margin: auto;
        width: 1.5rem; height: 1.5rem; background-color: #FFFFFF;
    }}
    .st-key-welcome_arrow_offer button::after {{
        -webkit-mask: url("{icons.data_uri('chevron_left', stroke_width=2.5)}") center / contain no-repeat;
        mask: url("{icons.data_uri('chevron_left', stroke_width=2.5)}") center / contain no-repeat;
    }}
    .st-key-welcome_arrow_seek button::after {{
        -webkit-mask: url("{icons.data_uri('chevron_right', stroke_width=2.5)}") center / contain no-repeat;
        mask: url("{icons.data_uri('chevron_right', stroke_width=2.5)}") center / contain no-repeat;
    }}
    .st-key-welcome_arrow_seek {{ align-items: flex-end !important; }}
    .st-key-welcome_arrow_seek [data-testid="stElementContainer"] {{ width: auto !important; }}
    .st-key-welcome_title_offer button, .st-key-welcome_title_seek button {{
        background: transparent !important; border: none !important; padding: 0 !important;
        box-shadow: none !important; min-height: 0 !important;
    }}
    .st-key-welcome_title_offer button p, .st-key-welcome_title_seek button p {{
        font-family: {FONT_DISPLAY} !important; font-weight: 700 !important;
        font-size: clamp(1.7rem, 8.4vw, 2.15rem) !important; line-height: 1.15;
    }}
    .st-key-welcome_title_offer button, .st-key-welcome_title_offer button > div {{
        justify-content: flex-start !important; text-align: left !important;
    }}
    .st-key-welcome_title_seek button, .st-key-welcome_title_seek button > div {{
        justify-content: flex-end !important; text-align: right !important;
    }}
    .welcome-tomato-slot {{ height: 0; position: relative; z-index: 5; text-align: center; }}
    .welcome-tomato {{
        position: absolute; left: 50%; top: 0; transform: translate(-50%, -50%);
        width: 6.2rem; height: 6.2rem; border-radius: 38%; background: {colors['cream']};
        display: flex; align-items: center; justify-content: center;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

with st.container(key="welcome_offer_half"):
    header(t("app_name").lower(), user=user, on_dark=True, size="1.35rem")
    with st.container(key="welcome_offer_spacer"):
        st.empty()
    with st.container(key="welcome_offer_bottom"):
        with st.container(key="welcome_arrow_offer"):
            arrow_offer = st.button("\u2190", key="btn_arrow_offer")
        with st.container(key="welcome_title_offer"):
            title_offer = st.button(t("welcome_offer_title"), key="btn_title_offer", width="stretch")
        st.markdown(f'<div style="opacity:0.9;">{t("welcome_offer_caption")}</div>', unsafe_allow_html=True)

st.markdown(
    f'<div class="welcome-tomato-slot"><div class="welcome-tomato">'
    f'{tomato_icon(size=64, body=colors["tomato"], leaf=colors["leaf"])}</div></div>',
    unsafe_allow_html=True,
)

with st.container(key="welcome_seek_half"):
    with st.container(key="welcome_arrow_seek"):
        arrow_seek = st.button("\u2192", key="btn_arrow_seek")
    with st.container(key="welcome_title_seek"):
        title_seek = st.button(t("welcome_seek_title"), key="btn_title_seek", width="stretch")
    st.markdown(
        f'<div style="opacity:0.9; text-align:right;">{t("welcome_seek_caption")}</div>',
        unsafe_allow_html=True,
    )

if arrow_offer or title_offer:
    st.session_state["mode"] = "offer"
    transitions.set_direction("left")
    st.switch_page("frontend/pages/offer.py")
if arrow_seek or title_seek:
    st.session_state["mode"] = "seek"
    st.session_state["preferred_kind"] = "food"
    transitions.set_direction("right")
    st.switch_page("frontend/pages/feed.py")
