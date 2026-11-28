# -*- coding: utf-8 -*-
"""Feed: review prompt, category pills + filters, offer cards and Moments."""
from datetime import datetime

import streamlit as st

from backend import queries
from frontend import filters, session, transitions
from frontend.components.header import header
from frontend.components.moment_card import moment_card, moment_css
from frontend.components.post_card import card_css, offer_card
from frontend.components.review_form import review_dialog, review_prompt
from frontend.i18n import t
from frontend.theme import active_colors

CATEGORIES = ["for_you", "food", "meal", "moments"]
CATEGORY_KIND = {"for_you": "both", "food": "food", "meal": "meal"}
OFFERS_PER_MOMENT = 2  # in "For you": one Moment after every two offers

session.require_login()
user = session.get_current_user()
header(t("welcome_seek_title"), back_to="frontend/pages/welcome.py", user=user)
transitions.play_once()
if st.session_state.get("mode") != "seek":
    st.info(t("choose_mode"))
    st.page_link("frontend/pages/welcome.py", label=t("go_welcome"))
    st.stop()

now = datetime.now()
colors = active_colors()
dark = st.session_state.get("dark_mode", False)
surface = "#2b2b2b" if dark else colors["white"]

card_css()
moment_css()
st.markdown(f"""
<style>
.st-key-review_prompt [data-testid="stMarkdownContainer"] {{ margin-bottom: 0 !important; }}
.st-key-review_prompt {{
    background: {surface}; border: 2px solid {colors['pale_green']}; border-radius: 24px;
    padding: 0.9rem 1rem; gap: 0.6rem !important;
}}
.st-key-review_prompt [data-testid="stPopover"] button {{
    background: {colors['pale_green']} !important; border: none !important; border-radius: 999px !important;
}}
.stApp .st-key-review_prompt [data-testid="stPopover"] button p {{
    color: {colors['leaf']} !important; font-weight: 600; font-size: 0.8rem !important; white-space: nowrap;
}}
.st-key-pillrow {{ flex-wrap: nowrap !important; align-items: center; }}
.st-key-pillrow > div:has(> .st-key-pills) {{ flex: 1 1 0 !important; min-width: 0 !important; }}
.st-key-pills [role="radiogroup"], .st-key-pills [data-testid="stButtonGroup"] > div {{
    flex-wrap: nowrap !important; overflow-x: auto; scrollbar-width: none; gap: 0.4rem !important;
}}
.st-key-pills button {{
    border-radius: 999px !important; background: {surface} !important; flex: 0 0 auto !important;
    border: 1px solid rgba(43,32,28,0.12) !important; padding: 0.35rem 0.85rem !important;
}}
.stApp .st-key-pills button[aria-checked="true"] {{ background: {colors['dark_text']} !important; }}
.stApp .st-key-pills button p {{ font-weight: 600; font-size: 0.85rem !important; white-space: nowrap; }}
.stApp .st-key-pills button[aria-checked="true"] p {{ color: #FFFFFF !important; }}
.st-key-fab_review {{
    position: fixed !important; z-index: 999991; width: auto !important;
    right: max(1rem, calc(50vw - 220px + 1rem));
    bottom: calc(4.3rem + env(safe-area-inset-bottom, 0px));
}}
.st-key-fab_review button {{
    background: {colors['leaf']} !important; border: none !important; border-radius: 999px !important;
    padding: 0.75rem 1.3rem !important; box-shadow: 0 6px 18px rgba(43,32,28,0.28);
}}
.stApp .st-key-fab_review button p {{ color: #FFFFFF !important; font-weight: 700; }}
.st-key-filterslot [data-testid="stPopover"] button {{ border-radius: 999px !important; background: {surface} !important; }}
.stApp .st-key-filterslot [data-testid="stPopover"] button p {{ font-size: 0.95rem !important; white-space: nowrap; }}
/* room for the floating button below the last card */
.stApp .block-container {{ padding-bottom: 10rem; }}
</style>
""", unsafe_allow_html=True)

if st.session_state.pop("review_thanks", False):
    st.success(t("review_thanks"))

pending = queries.get_pending_reviews(user["id"], now=now)
if pending:
    review_prompt(user, pending[0], now)

with st.container(key="pillrow", horizontal=True, gap="small"):
    with st.container(key="pills"):
        category = st.pills(
            "category", CATEGORIES, default="for_you", key="feed_category",
            format_func=lambda value: t(f"cat_{value}"), label_visibility="collapsed",
        ) or "for_you"  # tapping the active pill again deselects it
    filter_slot = st.container(key="filterslot", width="content")

if category == "moments":
    rows = []
else:
    with filter_slot:
        filter_values = filters.render_filters(CATEGORY_KIND[category], compact=True)
    filters.render_active_chips(filter_values)
    rows = filters.compute_rows(user, filter_values, now)

moments = queries.get_moments(user["id"]) if category in ("for_you", "moments") else []

if category == "moments":
    if not moments:
        st.info(t("empty_moments"))
    for moment in moments:
        moment_card(user, moment, now)
else:
    if not rows:
        st.info(t("empty_feed"))
    remaining = list(moments)
    for position, row in enumerate(rows, start=1):
        offer_card(user, row["post"], distance_km=row["distance_km"], score=row["score"], now=now)
        if position % OFFERS_PER_MOMENT == 0 and remaining:
            moment_card(user, remaining.pop(0), now)
    for moment in remaining:
        moment_card(user, moment, now)

with st.container(key="fab_review"):
    if st.button(f"＋ {t('review_button')}", key="fab_review_btn"):
        review_dialog(user, pending, now)
