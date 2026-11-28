# -*- coding: utf-8 -*-
"""The offer card used by Feed (and wherever open posts are listed): coloured
top band, title, clickable owner, rating, info row, tags and one big button.

Meals are always green with a bowl and food always red with a tub, and each
also says so in words, so colour is never the only signal.

Tapping the band or title opens the detail page: a transparent button is laid
over them with CSS (see _CSS).
"""
from datetime import datetime
from html import escape

import streamlit as st

from backend import queries, scoring, services
from frontend import icons, photos, timefmt
from frontend.components.avatar import avatar_html
from frontend.components.request_action import active_conversation, start_request
from frontend.components.stars import stars_html
from frontend.distance import format_distance
from frontend.i18n import t
from frontend.theme import FONT_DISPLAY, active_colors

# most informative first; "vegetarian" is left out when "vegan" already says it
_TAG_ORDER = ["vegan", "vegetarian", "gluten_free", "lactose_free", "nut_free", "egg_free", "halal"]
MAX_DIET_TAGS = 3


def card_css():
    """Styles for every offer card. Call once per page that shows cards."""
    colors = active_colors()
    dark = st.session_state.get("dark_mode", False)
    surface = "#2b2b2b" if dark else colors["white"]
    muted = "#b8aca6" if dark else colors["muted_text"]
    st.markdown(f"""
    <style>
    [class*="st-key-offercard_"] {{
        background: {surface}; border-radius: 24px; overflow: hidden;
        box-shadow: 0 2px 12px rgba(43,32,28,0.08); padding-bottom: 1.1rem; gap: 0.55rem !important;
    }}
    [class*="st-key-cardtap_"] {{ position: relative; gap: 0 !important; }}
    [class*="st-key-cardtap_"] > div:has(> [class*="st-key-open_"]),
    [class*="st-key-cardtap_"] [data-testid="stElementContainer"][class*="st-key-open_"] {{
        position: absolute !important; inset: 0; width: 100% !important; height: 100% !important; z-index: 2;
    }}
    [class*="st-key-open_"] div, [class*="st-key-open_"] button {{
        width: 100% !important; height: 100% !important;
    }}
    [class*="st-key-open_"] button {{ opacity: 0; cursor: pointer; }}
    [class*="st-key-open_"] button:focus-visible {{ opacity: 0.25; }}
    [class*="st-key-cardbody_"] {{ padding: 0 1.2rem; gap: 0.55rem !important; }}
    /* Streamlit pulls markdown blocks up by 1rem, which squeezes card rows */
    [class*="st-key-offercard_"] [data-testid="stMarkdownContainer"] {{ margin-bottom: 0 !important; }}
    .apt-band {{
        min-height: 7.4rem; display: flex; justify-content: space-between; align-items: flex-start;
        padding: 1rem 1.2rem; background-size: cover; background-position: center;
    }}
    .apt-pill {{
        display: inline-block; background: {colors['white']}; border-radius: 999px;
        padding: 0.2rem 0.75rem; font-size: 0.76rem; font-weight: 600; margin-right: 0.35rem;
    }}
    .stApp .apt-pill.meal, .stApp .apt-tag.meal {{ color: {colors['leaf']}; }}
    .stApp .apt-pill.food, .stApp .apt-tag.food {{ color: {colors['tomato']}; }}
    .stApp .apt-pill.match {{ color: {colors['muted_text']}; }}
    .stApp .apt-title.apt-title {{
        font-family: {FONT_DISPLAY}; font-weight: 700; font-size: 1.22rem; line-height: 1.25;
        padding: 0.9rem 1.2rem 0.25rem 1.2rem;
    }}
    .stApp .apt-muted, .stApp .apt-muted span {{ color: {muted}; font-size: 0.84rem; }}
    .apt-info {{ display: flex; flex-wrap: wrap; gap: 0.25rem 0.9rem; }}
    .apt-info span {{ white-space: nowrap; }}
    .apt-info svg {{ margin-right: 0.3rem; vertical-align: -3px !important; }}
    .apt-tag {{
        display: inline-block; border-radius: 999px; padding: 0.15rem 0.65rem;
        font-size: 0.76rem; font-weight: 600; margin: 0 0.35rem 0.35rem 0;
    }}
    .apt-tag.meal {{ background: {colors['pale_green']}; }}
    .apt-tag.food {{ background: {colors['pale_red']}; }}

    [class*="st-key-owner_"] {{ flex-wrap: nowrap !important; }}
    [class*="st-key-owner_"] > div:first-child {{ flex: 0 0 auto !important; width: auto !important; }}
    [class*="st-key-owner_"] > div:last-child {{ flex: 1 1 0 !important; min-width: 0 !important; }}
    [class*="st-key-owner_"] button > div, [class*="st-key-owner_"] button span,
    [class*="st-key-owner_"] button [data-testid="stMarkdownContainer"] {{
        justify-content: flex-start !important; text-align: left !important; width: 100%;
    }}
    [class*="st-key-owner_"] button p {{ white-space: normal !important; line-height: 1.3; }}
    [class*="st-key-owner_"] button {{
        white-space: normal !important; height: auto !important;
        border: none !important; background: transparent !important; padding: 0 !important;
        min-height: 0 !important; text-align: left; justify-content: flex-start !important;
    }}
    .stApp [class*="st-key-owner_"] button p {{ font-size: 0.86rem !important; color: {muted}; text-align: left; }}

    [class*="st-key-cta_"] button {{
        border: none !important; border-radius: 16px !important; min-height: 2.9rem;
    }}
    [class*="st-key-cta_meal_"] button {{ background: {colors['leaf']} !important; }}
    [class*="st-key-cta_food_"] button {{ background: {colors['tomato']} !important; }}
    .stApp [class*="st-key-cta_"] button p {{
        color: #FFFFFF !important; font-weight: 600 !important; font-size: 0.98rem !important;
    }}
    </style>
    """, unsafe_allow_html=True)


def diet_tags(ingredients):
    """Up to three short labels for a dish, or "No diet info" without ingredients."""
    if not ingredients:
        return [t("no_diet_info")]
    diets = scoring.dish_diets(ingredients)
    names = [column for column in _TAG_ORDER if diets.get(column)]
    if "vegan" in names and "vegetarian" in names:
        names.remove("vegetarian")
    return [t(f"diet_{column}") for column in names[:MAX_DIET_TAGS]]


def item_summary(ingredients):
    """"Yogurt, veggies, bread" -- what is in a food bag."""
    if not ingredients:
        return t("no_diet_info")
    names = [ingredient["name"] for ingredient in ingredients[:3]]
    return ", ".join([names[0]] + [name.lower() for name in names[1:]])


def owner_line(post):
    """"Hosted by Marco · 2nd year, Engineering" / "From Sara · Erasmus student"."""
    owner = post["owner"]
    first_name = owner["name"].split()[0]
    key = "hosted_by" if post["kind"] == "meal" else "from_owner"
    line = t(key, name=first_name)
    programme = owner.get("study_year_programme") or owner.get("university")
    return f"{line} · {programme}" if programme else line


def time_text(post, now):
    if post["kind"] == "meal":
        return timefmt.day_time(post["event_at"], now)
    deadline = post.get("pickup_end") or post["expiry_at"]
    return timefmt.pickup_by(queries.parse_ts(deadline), now)


def type_label(post):
    return t(queries.meal_type(post)) if post["kind"] == "meal" else t("food_to_rescue")


def open_detail(user, post, now):
    st.session_state["selected_post_id"] = post["id"]
    services.log_view(user["id"], post["id"], now=now)
    st.switch_page("frontend/pages/post_detail.py")


def _band_html(post, score):
    colors = active_colors()
    kind = post["kind"]
    art_color = colors["leaf"] if kind == "meal" else colors["tomato"]
    background = colors["pale_green"] if kind == "meal" else colors["pale_red"]
    art = (icons.bowl_icon if kind == "meal" else icons.tub_icon)(size=64, color=art_color)

    style = f"background-color:{background};"
    photo_url = post.get("photo_url") or ""
    if photos.is_real_photo(photo_url):
        style += f'background-image:url("{photos.image_src(photo_url, photos.FALLBACK_POST)}");min-height:11rem;'
        art = ""

    pills = f'<span class="apt-pill {kind}">{escape(type_label(post))}</span>'
    if score is not None:
        pills += f'<span class="apt-pill match">{escape(t("match_percent", score=f"{score:.0f}"))}</span>'
    return f'<div class="apt-band" style="{escape(style)}"><div>{pills}</div>{art}</div>'


def offer_card(user, post, distance_km=None, score=None, now=None):
    now = now or datetime.now()
    owner = post["owner"]
    kind = post["kind"]
    post_id = post["id"]

    with st.container(key=f"offercard_{kind}_{post_id}"):
        with st.container(key=f"cardtap_{post_id}"):
            st.markdown(
                f'{_band_html(post, score)}<div class="apt-title">{escape(post["title"])}</div>',
                unsafe_allow_html=True,
            )
            if st.button(t("view_details"), key=f"open_{post_id}"):
                open_detail(user, post, now)

        with st.container(key=f"cardbody_{post_id}"):
            with st.container(key=f"owner_{post_id}", horizontal=True, vertical_alignment="center", gap="small"):
                st.markdown(avatar_html(owner, size=32), unsafe_allow_html=True, width="content")
                if st.button(owner_line(post), key=f"user_link_card_{post_id}_{owner['id']}"):
                    st.session_state["viewed_user_id"] = owner["id"]
                    st.switch_page("frontend/pages/public_profile.py")

            rating = post.get("owner_rating")
            if rating:
                count = post["owner_rating_count"]
                reviews = t("reviews_count_one" if count == 1 else "reviews_count", n=count)
                rating_text = f"{rating:.1f} · {reviews}"
                st.markdown(
                    f'<div class="apt-muted">{stars_html(rating)} <span>{escape(rating_text)}</span></div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(f'<div class="apt-muted">{escape(t("new_user"))}</div>', unsafe_allow_html=True)

            info = [("clock", time_text(post, now))]
            if kind == "meal":
                info.append(("seat", t("seats_left", n=post["meal"]["seats_left"])))
            if distance_km is not None:
                info.append(("pin", format_distance(distance_km)))
            price = float((post.get("food") or post.get("meal") or {}).get("price_eur") or 0)
            if price > 0:
                info.append(("tag", f"{price:.2f} €"))
            spans = "".join(f"<span>{icons.icon(name, size=15)}{escape(str(text))}</span>" for name, text in info)
            st.markdown(f'<div class="apt-muted apt-info">{spans}</div>', unsafe_allow_html=True)

            labels = diet_tags(post["ingredients"]) if kind == "meal" else [item_summary(post["ingredients"])]
            tags = "".join(f'<span class="apt-tag {kind}">{escape(label)}</span>' for label in labels)
            if tags:
                st.markdown(f"<div>{tags}</div>", unsafe_allow_html=True)

            if str(post["user_id"]) == str(user["id"]) or post["status"] != "open" or queries.is_past(post, now):
                return
            conversation = active_conversation(user["id"], post_id)
            label = t("open_chat") if conversation else t("cta_meal" if kind == "meal" else "cta_food")
            with st.container(key=f"cta_{kind}_{post_id}"):
                if st.button(label, key=f"request_{post_id}", width="stretch"):
                    if conversation:
                        st.session_state["selected_conversation_id"] = conversation["id"]
                        st.switch_page("frontend/pages/conversation.py")
                    start_request(post_id, user["id"], now)
