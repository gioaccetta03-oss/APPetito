# -*- coding: utf-8 -*-
"""Offer home: host a meal or give away food, your CO2 total, and your current
offers with the requests waiting for an answer."""
from datetime import datetime
from html import escape

import streamlit as st

from backend import queries, scoring, services
from frontend import icons, session, timefmt, transitions
from frontend.components.avatar import avatar_html
from frontend.components.header import header
from frontend.components.post_card import open_detail
from frontend.i18n import t
from frontend.theme import FONT_DISPLAY, active_colors

session.require_login()
user = session.get_current_user()
st.session_state["mode"] = "offer"
header(t("welcome_offer_title"), back_to="frontend/pages/welcome.py", user=user, mode="offer")
transitions.play_once()

now = datetime.now()
colors = active_colors()
dark = st.session_state.get("dark_mode", False)
surface = "#2b2b2b" if dark else colors["white"]
muted = colors["muted_text"]

st.markdown(f"""
<style>
.st-key-bigcards {{ flex-wrap: nowrap !important; align-items: stretch !important; }}
.st-key-bigcards > div {{ flex: 1 1 0 !important; min-width: 0 !important; align-self: stretch; display: flex; }}
.st-key-bigcard_meal, .st-key-bigcard_food {{
    position: relative; border-radius: 26px; padding: 1.1rem 1rem; gap: 0 !important; height: 100%;
}}
.st-key-bigcard_meal {{ background: {colors['tomato']}; }}
.st-key-bigcard_food {{ background: {surface}; border: 2px solid {colors['pale_red']}; }}
.stApp .st-key-bigcard_meal div {{ color: #FFFFFF; }}
.stApp .apt-big-title.apt-big-title {{ font-family: {FONT_DISPLAY}; font-weight: 700; font-size: 1.3rem; line-height: 1.2; margin: 0.7rem 0 0.35rem 0; }}
.apt-big-sub {{ font-size: 0.8rem; opacity: 0.85; }}

/* invisible buttons laid over a card */
[class*="st-key-over_"] {{ position: absolute !important; inset: 0; width: 100% !important; height: 100% !important; z-index: 2; }}
div:has(> [class*="st-key-over_"]) {{ position: absolute !important; inset: 0; }}
[class*="st-key-over_"] div, [class*="st-key-over_"] button {{ width: 100% !important; height: 100% !important; min-height: 0 !important; }}
[class*="st-key-over_"] button {{ opacity: 0; cursor: pointer; }}
[class*="st-key-over_"] button:focus-visible {{ opacity: 0.25; }}

.apt-banner {{ display: flex; gap: 0.85rem; align-items: center; background: {colors['pale_red']}; border-radius: 22px; padding: 0.85rem 1rem; }}
.apt-banner-icon {{ width: 2.6rem; height: 2.6rem; border-radius: 50%; background: {colors['white']}; display: flex; align-items: center; justify-content: center; flex: 0 0 auto; }}
.stApp .apt-banner div {{ color: {colors['dark_text']}; }}
.stApp .apt-section-title.apt-section-title {{ font-family: {FONT_DISPLAY}; font-weight: 700; font-size: 1.35rem; }}

[class*="st-key-mycard_"] {{ background: {surface}; border-radius: 24px; padding: 0.9rem 1rem; gap: 0.6rem !important; box-shadow: 0 2px 10px rgba(43,32,28,0.06); }}
[class*="st-key-mycardhead_"] {{ position: relative; gap: 0 !important; }}
.apt-offer {{ display: flex; gap: 0.8rem; align-items: center; }}
.apt-offer-icon {{ width: 3.6rem; height: 3.6rem; border-radius: 18px; display: flex; align-items: center; justify-content: center; flex: 0 0 auto; }}
.stApp .apt-offer-title.apt-offer-title {{ font-family: {FONT_DISPLAY}; font-weight: 700; font-size: 1.08rem; line-height: 1.25; }}
.stApp .apt-small {{ color: {muted}; font-size: 0.8rem; }}
.apt-status {{ margin-left: auto; background: rgba(122,106,98,0.13); border-radius: 10px; padding: 0.2rem 0.55rem; font-size: 0.72rem; font-weight: 700; white-space: nowrap; }}
.apt-bar {{ height: 0.5rem; border-radius: 99px; background: rgba(122,106,98,0.14); overflow: hidden; }}
.apt-bar div {{ height: 100%; background: {colors['tomato']}; border-radius: 99px; }}
.stApp .apt-requests {{ color: {muted}; font-size: 0.74rem; font-weight: 700; letter-spacing: 0.06em; }}

[class*="st-key-request_row_"] {{ flex-wrap: nowrap !important; align-items: center; }}
[class*="st-key-request_row_"] > div {{ flex: 0 0 auto !important; width: auto !important; }}
[class*="st-key-request_row_"] > div:has(> [class*="st-key-requester_"]) {{ flex: 1 1 0 !important; min-width: 0 !important; }}
[class*="st-key-requester_"] {{ gap: 0 !important; }}
[class*="st-key-requester_"] button {{ border: none !important; background: transparent !important; padding: 0 !important; min-height: 0 !important; height: auto !important; }}
.stApp [class*="st-key-requester_"] button p {{ font-weight: 700; }}
[class*="st-key-reject_"] button {{ width: 2.7rem; height: 2.7rem; border-radius: 999px !important; padding: 0 !important; background: {surface} !important; }}
[class*="st-key-approve_"] button {{ background: {colors['tomato']} !important; border: none !important; min-height: 2.7rem; }}
.stApp [class*="st-key-approve_"] button p {{ color: #FFFFFF !important; font-weight: 700; }}
</style>
""", unsafe_allow_html=True)

if st.session_state.pop("offer_published", False):
    st.success(t("published"))

with st.container(key="bigcards", horizontal=True, gap="small"):
    for kind, art, art_color, title_key, sub_key, page in (
        ("meal", icons.bowl_icon, "#FFFFFF", "host_meal_title", "host_meal_sub", "host_meal"),
        ("food", icons.tub_icon, colors["tomato"], "give_food_title", "give_food_sub", "give_food"),
    ):
        with st.container(key=f"bigcard_{kind}"):
            st.markdown(
                f'<div>{art(size=62, color=art_color)}<div class="apt-big-title">{escape(t(title_key))}</div>'
                f'<div class="apt-big-sub">{escape(t(sub_key))}</div></div>',
                unsafe_allow_html=True,
            )
            with st.container(key=f"over_{page}"):
                if st.button(t(title_key), key=f"go_{page}"):
                    st.switch_page(f"frontend/pages/{page}.py")

co2 = queries.get_user_stats(user["id"])["co2_kg"]
co2_text = f"{co2:.0f}" if co2 >= 10 else f"{co2:.1f}".replace(".0", "")
st.markdown(
    f'<div class="apt-banner"><div class="apt-banner-icon">'
    f'{icons.icon("leaf_solid", size=22, color=colors["leaf"], fill=colors["leaf"])}</div>'
    f'<div><div style="font-weight:700;">{escape(t("co2_banner", kg=co2_text))}</div>'
    f'<div class="apt-small">{escape(t("co2_banner_sub"))}</div></div></div>',
    unsafe_allow_html=True,
)


def _requester_line(person):
    rating = queries.get_user_rating(person["id"])
    parts = [f"★ {rating:.1f}" if rating else t("new_user")]
    parts += [t(f"diet_{column}") for column in scoring.user_needed_diets(person)[:2]]
    return " · ".join(parts)


def _request_row(match, post):
    person = queries.get_user(match["requester_id"])
    if person is None:
        return
    with st.container(key=f"request_row_{match['id']}", horizontal=True, gap="small"):
        st.markdown(avatar_html(person, size=42), unsafe_allow_html=True, width="content")
        with st.container(key=f"requester_{match['id']}"):
            if st.button(person["name"].split()[0], key=f"user_link_request_{match['id']}_{person['id']}"):
                st.session_state["viewed_user_id"] = person["id"]
                st.switch_page("frontend/pages/public_profile.py")
            st.markdown(f'<div class="apt-small">{escape(_requester_line(person))}</div>', unsafe_allow_html=True)
        with st.container(key=f"reject_{match['id']}", width="content"):
            declined = st.button("✕", key=f"decline_{match['id']}", help=t("decline"))
        too_late = now > services.request_deadline(match, post)
        with st.container(key=f"approve_{match['id']}", width="content"):
            accepted = st.button(t("accept"), key=f"accept_{match['id']}", disabled=too_late,
                                 help=t("deadline_passed") if too_late else None)
    try:
        if accepted:
            services.accept_request(match["id"], now=now)
            st.rerun()
        if declined:
            services.decline_request(match["id"], now=now)
            st.rerun()
    except services.ServiceError as error:
        st.error(str(error))


def _offer_card(item):
    post = item["post"]
    is_meal = post["kind"] == "meal"
    art = (icons.bowl_icon if is_meal else icons.tub_icon)(
        size=42, color=colors["tomato"] if is_meal else muted)
    tile = colors["pale_red"] if is_meal else "rgba(122,106,98,0.12)"
    pill = ""
    if is_meal:
        total = int(post["meal"]["seats_total"])
        taken = total - int(post["meal"]["seats_left"])
        line = f"{timefmt.day_time(item['when'], now)} · {t('seats_taken', taken=taken, total=total)}"
    else:
        count = item["interested"]
        people = t("interested_one") if count == 1 else t("interested_many", n=count)
        line = f"{timefmt.day(item['when'], now)} · {people}"
        pill = f'<span class="apt-status">{escape(t("pill_" + item["status"]))}</span>'

    with st.container(key=f"mycard_{post['id']}"):
        with st.container(key=f"mycardhead_{post['id']}"):
            st.markdown(
                f'<div class="apt-offer"><div class="apt-offer-icon" style="background:{tile}">{art}</div>'
                f'<div style="min-width:0;"><div class="apt-offer-title">{escape(post["title"])}</div>'
                f'<div class="apt-small">{escape(line)}</div></div>{pill}</div>',
                unsafe_allow_html=True,
            )
            with st.container(key=f"over_post_{post['id']}"):
                if st.button(t("view_details"), key=f"offer_open_{post['id']}"):
                    open_detail(user, post, now)
        if is_meal:
            share = round(100 * taken / total) if total else 0
            st.markdown(f'<div class="apt-bar"><div style="width:{share}%"></div></div>', unsafe_allow_html=True)
        if item["pending"]:
            heading = t("requests_to_join" if is_meal else "requests_to_pick")
            st.markdown(f'<div class="apt-requests">{escape(heading.upper())}</div>', unsafe_allow_html=True)
            for match in item["pending"]:
                _request_row(match, post)


board = queries.get_offer_board(user["id"], now)
heading = "table_tonight" if any(item["tonight"] for item in board) else "your_tables"
st.markdown(f'<div class="apt-section-title">{escape(t(heading))}</div>', unsafe_allow_html=True)
if not board:
    st.info(t("no_tables"))
for item in board:
    _offer_card(item)
