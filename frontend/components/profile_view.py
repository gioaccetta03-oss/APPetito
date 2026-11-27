# -*- coding: utf-8 -*-
"""The profile layout, shared by your own profile and other students'."""
from datetime import datetime
from html import escape

import streamlit as st

from backend import queries, scoring, services
from frontend import photos, timefmt
from frontend.components.avatar import avatar_html
from frontend.components.stars import stars_html
from frontend.i18n import t
from frontend.theme import FONT_DISPLAY, active_colors

MAX_PHOTOS_SHOWN = 12


def _css():
    colors = active_colors()
    dark = st.session_state.get("dark_mode", False)
    surface = "#2b2b2b" if dark else colors["white"]
    muted = colors["muted_text"]
    st.markdown(f"""
    <style>
    .apt-prof-head {{ display: flex; gap: 1rem; align-items: center; }}
    .stApp .apt-prof-name.apt-prof-name {{ font-family: {FONT_DISPLAY}; font-weight: 700; font-size: 1.65rem; line-height: 1.2; }}
    .stApp .apt-prof-muted, .stApp .apt-prof-muted span {{ color: {muted}; font-size: 0.85rem; }}
    .apt-hosttag {{ display: inline-block; border-radius: 999px; padding: 0.25rem 0.75rem; margin: 0 0.4rem 0.4rem 0; font-size: 0.78rem; font-weight: 700; }}
    .stApp .apt-hosttag.c0 {{ background: {colors['pale_green']}; color: {colors['leaf']}; }}
    .stApp .apt-hosttag.c1 {{ background: {colors['pale_red']}; color: {colors['tomato']}; }}
    .stApp .apt-hosttag.c2 {{ background: rgba(122,106,98,0.13); color: {muted}; }}
    .apt-stats {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 0.55rem; }}
    .apt-stat {{ background: {surface}; border-radius: 18px; padding: 0.7rem 0.3rem; text-align: center; }}
    .stApp .apt-stat b {{ display: block; font-family: {FONT_DISPLAY}; font-size: 1.35rem; }}
    .stApp .apt-stat span {{ color: {muted}; font-size: 0.74rem; }}

    .st-key-profile_actions {{ flex-wrap: nowrap !important; }}
    .st-key-profile_actions > div {{ flex: 1 1 0 !important; min-width: 0 !important; }}
    .st-key-profile_actions button {{ border-radius: 16px !important; min-height: 2.9rem; width: 100% !important; }}
    .st-key-follow_off button {{ background: {colors['leaf']} !important; border: none !important; }}
    .stApp .st-key-follow_off button p {{ color: #FFFFFF !important; }}
    .st-key-follow_on button, .st-key-message_user button, .st-key-edit_profile button {{ background: {surface} !important; }}
    .stApp .st-key-profile_actions button p {{ font-weight: 600; }}

    /* tabs with an underline on the active one */
    .st-key-profiletabs [role="radiogroup"] {{ width: 100% !important; flex-wrap: nowrap !important; gap: 0 !important; }}
    .st-key-profiletabs div {{ width: 100% !important; max-width: 100% !important; }}
    .stApp .st-key-profiletabs button p {{ white-space: nowrap; }}
    .st-key-profiletabs button {{
        flex: 1 1 0 !important; background: transparent !important; border: none !important;
        border-bottom: 2px solid rgba(43,32,28,0.1) !important; border-radius: 0 !important; justify-content: center;
    }}
    .st-key-profiletabs button[aria-checked="true"] {{ border-bottom: 3px solid {colors['leaf']} !important; }}
    .stApp .st-key-profiletabs button p {{ font-weight: 600; color: {muted}; }}
    .stApp .st-key-profiletabs button[aria-checked="true"] p {{ color: inherit; }}

    .apt-photos {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 0.45rem; }}
    .apt-photos img {{ width: 100%; aspect-ratio: 1; object-fit: cover; border-radius: 16px; }}
    .stApp .apt-bigrating {{ font-family: {FONT_DISPLAY}; font-weight: 700; font-size: 2.7rem; line-height: 1; }}
    [class*="st-key-reviewcard_"] {{ background: {surface}; border-radius: 20px; padding: 0.8rem 1rem; gap: 0.35rem !important; }}
    [class*="st-key-reviewcard_"] [data-testid="stMarkdownContainer"] {{ margin-bottom: 0 !important; }}
    [class*="st-key-reviewhead_"] {{ flex-wrap: nowrap !important; }}
    [class*="st-key-reviewhead_"] button {{ border: none !important; background: transparent !important; padding: 0 !important; min-height: 0 !important; }}
    .stApp [class*="st-key-reviewhead_"] button p {{ font-weight: 700; }}
    </style>
    """, unsafe_allow_html=True)


def _identity(person, rating, count):
    programme = person.get("study_year_programme") or person.get("university") or ""
    if rating:
        key = "reviews_count_one" if count == 1 else "reviews_count"
        rating_line = f'{stars_html(rating)} <span>{rating:.1f} · {escape(t(key, n=count))}</span>'
    else:
        rating_line = f"<span>{escape(t('new_user'))}</span>"
    st.markdown(
        f'<div class="apt-prof-head">{avatar_html(person, size=84)}<div>'
        f'<div class="apt-prof-name">{escape(person["name"])}</div>'
        f'<div class="apt-prof-muted">{escape(programme)}</div>'
        f'<div class="apt-prof-muted">{rating_line}</div></div></div>',
        unsafe_allow_html=True,
    )


def _about(person):
    if person.get("bio"):
        st.markdown(f'<div>{escape(person["bio"])}</div>', unsafe_allow_html=True)
    tags = [tag.strip() for tag in str(person.get("host_tags") or "").split(";") if tag.strip()]
    if tags:
        chips = "".join(f'<span class="apt-hosttag c{i % 3}">{escape(tag)}</span>' for i, tag in enumerate(tags))
        st.markdown(f"<div>{chips}</div>", unsafe_allow_html=True)
    details = []
    for column, key in (("languages", "languages_label"), ("interests", "interests_label")):
        if person.get(column):
            details.append(f"{t(key)}: {str(person[column]).replace(';', ', ')}")
    needs = scoring.user_needed_diets(person)
    if needs:
        details.append(f"{t('diet_needs_label')}: " + ", ".join(t(f"diet_{column}") for column in needs))
    if details:
        lines = "<br>".join(escape(line) for line in details)
        st.markdown(f'<div class="apt-prof-muted">{lines}</div>', unsafe_allow_html=True)


def _stats(person_id):
    stats = queries.get_user_stats(person_id)
    cells = [(stats["tables_hosted"], "tables_hosted"), (stats["guests"], "guests_stat"),
             (f"{stats['co2_kg']:.0f} kg" if stats["co2_kg"] >= 10 else f"{stats['co2_kg']:.1f} kg", "co2_saved")]
    html = "".join(f'<div class="apt-stat"><b>{value}</b><span>{escape(t(key))}</span></div>'
                   for value, key in cells)
    st.markdown(f'<div class="apt-stats">{html}</div>', unsafe_allow_html=True)


def _actions(viewer, person):
    with st.container(key="profile_actions", horizontal=True, gap="small"):
        if str(viewer["id"]) == str(person["id"]):
            with st.container(key="edit_profile"):
                if st.button(t("edit_profile"), key="edit_profile_btn", width="stretch"):
                    st.switch_page("frontend/pages/settings.py")
            return
        following = queries.is_following(viewer["id"], person["id"])
        with st.container(key="follow_on" if following else "follow_off"):
            if st.button(f"✓ {t('following')}" if following else t("follow"),
                         key="follow_btn", width="stretch"):
                services.toggle_follow(viewer["id"], person["id"])
                st.rerun()
        with st.container(key="message_user"):
            if st.button(t("message_button"), key="message_btn", width="stretch"):
                conversation = services.open_direct_conversation(viewer["id"], person["id"])
                st.session_state["selected_conversation_id"] = conversation["id"]
                st.switch_page("frontend/pages/conversation.py")


def _photo_tab(person):
    urls = queries.get_user_photos(person["id"])[:MAX_PHOTOS_SHOWN]
    if not urls:
        st.info(t("no_photos"))
        return
    st.markdown(f'<div class="apt-prof-muted">{escape(t("photos_shared", name=person["name"].split()[0]))}</div>',
                unsafe_allow_html=True)
    images = "".join(f'<img alt="" src="{escape(photos.image_src(url, photos.FALLBACK_POST))}"/>' for url in urls)
    st.markdown(f'<div class="apt-photos">{images}</div>', unsafe_allow_html=True)


def _review_tab(person, rating, count, now):
    reviews = sorted(queries.get_user_reviews(person["id"]),
                     key=lambda r: queries.parse_ts(r["created_at"]), reverse=True)
    if not reviews:
        st.info(t("no_reviews"))
        return
    st.markdown(
        f'<div style="display:flex;gap:0.9rem;align-items:center;"><span class="apt-bigrating">{rating:.1f}</span>'
        f'<div>{stars_html(rating, size=20)}<div class="apt-prof-muted">'
        f'{escape(t("reviews_from_guests_one" if count == 1 else "reviews_from_guests", n=count))}</div></div></div>',
        unsafe_allow_html=True,
    )
    for review in reviews:
        reviewer = queries.get_user(review["reviewer_id"])
        if reviewer is None:
            continue
        with st.container(key=f"reviewcard_{review['id']}"):
            with st.container(key=f"reviewhead_{review['id']}", horizontal=True,
                              vertical_alignment="center", gap="small"):
                st.markdown(avatar_html(reviewer, size=36), unsafe_allow_html=True, width="content")
                if st.button(reviewer["name"].split()[0], key=f"user_link_review_{review['id']}_{reviewer['id']}"):
                    st.session_state["viewed_user_id"] = reviewer["id"]
                    st.switch_page("frontend/pages/public_profile.py")
                st.space("stretch")
                st.markdown(stars_html(review["rating"], size=14), unsafe_allow_html=True, width="content")
            st.markdown(
                f'<div>{escape(str(review.get("comment") or ""))}</div>'
                f'<div class="apt-prof-muted">{escape(timefmt.ago(queries.parse_ts(review["created_at"]), now))}</div>',
                unsafe_allow_html=True,
            )


def render_profile(viewer, person):
    """Everything from the avatar down to the Photos / Reviews tabs."""
    now = datetime.now()
    _css()
    rating, count = queries.get_user_rating_stats(person["id"])
    _identity(person, rating, count)
    _about(person)
    _stats(person["id"])
    _actions(viewer, person)
    with st.container(key="profiletabs"):
        tab = st.pills("tab", ["photos", "reviews"], default="photos", key="profile_tab",
                       format_func=lambda value: t(f"tab_{value}"), label_visibility="collapsed") or "photos"
    if tab == "photos":
        _photo_tab(person)
    else:
        _review_tab(person, rating, count, now)
