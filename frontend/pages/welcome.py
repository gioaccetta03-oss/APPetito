# -*- coding: utf-8 -*-
"""Welcome: a full-bleed red (Offer) / green (Seek) split screen.

The Food/Meal choice no longer lives here -- it happens inside each mode
(Feed's category pills for Seek, the two big cards on Offer's home for
Offer). Reachable again any time via the "switch Seek/Offer" link shown on
Feed/Map.
"""
import streamlit as st

from frontend import session
from frontend.i18n import t
from frontend.icons import tomato_icon
from frontend.theme import active_colors

session.require_login()
user = session.get_current_user()
colors = active_colors()

st.markdown(
    f"""
    <style>
    .st-key-welcome_offer_half, .st-key-welcome_offer_half > div,
    .st-key-welcome_seek_half, .st-key-welcome_seek_half > div {{
        box-shadow: none !important;
        border: none !important;
    }}
    .st-key-welcome_offer_half, .st-key-welcome_offer_half > div {{
        background: {colors['tomato']} !important;
        border-radius: 0 !important;
        margin: -1rem -1rem 0 -1rem;
        padding: 1.5rem 1.5rem 3rem 1.5rem;
    }}
    .st-key-welcome_seek_half, .st-key-welcome_seek_half > div {{
        background: {colors['leaf']} !important;
        border-radius: 0 0 {24}px {24}px !important;
        margin: 0 -1rem -1rem -1rem;
        padding: 2.5rem 1.5rem 2.5rem 1.5rem;
    }}
    .st-key-welcome_offer_half *, .st-key-welcome_seek_half * {{
        color: white !important;
    }}
    .st-key-welcome_arrow_offer button, .st-key-welcome_arrow_seek button {{
        background: rgba(255,255,255,0.25) !important;
        border: none !important;
        border-radius: 999px !important;
        width: 3.2rem !important;
        height: 3.2rem !important;
        box-shadow: none !important;
    }}
    .st-key-welcome_arrow_offer button p, .st-key-welcome_arrow_seek button p {{
        font-size: 1.3rem !important;
        color: white !important;
    }}
    .st-key-welcome_title_offer button, .st-key-welcome_title_seek button {{
        background: transparent !important;
        border: none !important;
        padding: 0 !important;
        box-shadow: none !important;
        width: 100% !important;
        display: flex !important;
    }}
    .st-key-welcome_title_offer button p, .st-key-welcome_title_seek button p {{
        font-family: 'Fredoka', sans-serif !important;
        font-weight: 700 !important;
        font-size: 2rem !important;
        color: white !important;
    }}
    .st-key-welcome_title_seek button, .st-key-welcome_title_seek button > div {{
        justify-content: flex-end !important;
    }}
    .st-key-welcome_title_offer, .st-key-welcome_title_seek {{
        width: 100% !important;
        display: block !important;
    }}
    .st-key-welcome_title_offer > div, .st-key-welcome_title_seek > div {{
        width: 100% !important;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

with st.container(key="welcome_offer_half"):
    st.markdown(
        "<div style=\"font-family:'Fredoka',sans-serif;font-weight:700;font-size:1.2rem;\">"
        f"{t('app_name').lower()}</div>",
        unsafe_allow_html=True,
    )
    st.write("")
    with st.container(key="welcome_arrow_offer"):
        arrow_offer = st.button("←", key="btn_arrow_offer")
    with st.container(key="welcome_title_offer"):
        title_offer = st.button(t("welcome_offer_title"), key="btn_title_offer")
    st.markdown(f'<div style="opacity:0.9;">{t("welcome_offer_caption")}</div>', unsafe_allow_html=True)

st.markdown(
    f'''<div style="text-align:center; margin-top:-2.6rem; margin-bottom:-2.6rem; position:relative; z-index:5;">
        <div style="display:inline-flex; align-items:center; justify-content:center;
                    width:5.2rem; height:5.2rem; border-radius:50%;
                    background:#FFF6EC; box-shadow:0 2px 8px rgba(0,0,0,0.15);">
            {tomato_icon(size=40, body=colors["tomato"], leaf=colors["leaf"])}
        </div>
    </div>''',
    unsafe_allow_html=True,
)

with st.container(key="welcome_seek_half"):
    col_spacer, col_arrow = st.columns([4, 1])
    with col_arrow:
        with st.container(key="welcome_arrow_seek"):
            arrow_seek = st.button("→", key="btn_arrow_seek")
    with st.container(key="welcome_title_seek"):
        title_seek = st.button(t("welcome_seek_title"), key="btn_title_seek")
    st.markdown(
        f'<div style="opacity:0.9; text-align:right;">{t("welcome_seek_caption")}</div>',
        unsafe_allow_html=True,
    )

if arrow_offer or title_offer:
    st.session_state["mode"] = "offer"
    st.switch_page("frontend/pages/offer.py")
if arrow_seek or title_seek:
    st.session_state["mode"] = "seek"
    st.session_state["preferred_kind"] = "food"
    st.switch_page("frontend/pages/feed.py")
