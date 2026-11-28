# -*- coding: utf-8 -*-
"""Post detail: photos, owner, the facts, "why this match?", the approximate
area and the request button.

Requesting opens a conversation and sends you straight there -- see
backend/services.request_item() and frontend/pages/conversation.py.
"""
from datetime import datetime
from html import escape

import folium
import streamlit as st
from streamlit_folium import st_folium

from backend import geo, queries, scoring
from frontend import icons, navigation_history, photos, session, timefmt
from frontend.components.avatar import avatar_html
from frontend.components.header import header
from frontend.components.post_card import item_summary, time_text, type_label
from frontend.components.request_action import active_conversation, start_request
from frontend.components.score_breakdown import render_score_breakdown
from frontend.components.stars import stars_html
from frontend.distance import format_distance
from frontend.i18n import t
from frontend.theme import FONT_DISPLAY, active_colors

session.require_login()
user = session.get_current_user()
now = datetime.now()
header(t("post_detail_title"), back_to=navigation_history.back_page("post_detail"), user=user)

post_id = st.session_state.get("selected_post_id")
if not post_id:
    st.info(t("pick_post"))
    st.stop()
post = queries.get_post_detail(post_id)
if post is None:
    st.error(t("post_gone"))
    st.stop()

colors = active_colors()
dark = st.session_state.get("dark_mode", False)
surface = "#2b2b2b" if dark else colors["white"]
kind = post["kind"]
is_meal = kind == "meal"
accent = colors["leaf"] if is_meal else colors["tomato"]
pale = colors["pale_green"] if is_meal else colors["pale_red"]
owner = post["owner"]
is_own_post = str(post["user_id"]) == str(user["id"])

st.markdown(f"""
<style>
.apt-hero {{ border-radius: 24px; min-height: 11rem; display: flex; align-items: center; justify-content: center;
    background-color: {pale}; position: relative; background-size: cover; background-position: center; }}
.apt-hero-tag {{ position: absolute; left: 1rem; top: 1rem; background: {colors['white']}; border-radius: 999px;
    padding: 0.2rem 0.75rem; font-size: 0.76rem; font-weight: 700; }}
.stApp .apt-hero-tag {{ color: {accent}; }}
.apt-thumbs {{ display: flex; gap: 0.5rem; overflow-x: auto; }}
.apt-thumbs img {{ width: 5rem; height: 5rem; object-fit: cover; border-radius: 16px; flex: 0 0 auto; }}
.stApp .apt-detail-title.apt-detail-title {{ font-family: {FONT_DISPLAY}; font-weight: 700; font-size: 1.55rem; line-height: 1.2; }}
.stApp .apt-detail-heading.apt-detail-heading {{ font-family: {FONT_DISPLAY}; font-weight: 700; font-size: 1.1rem; }}
.st-key-detail_owner {{ flex-wrap: nowrap !important; }}
.st-key-detail_owner > div:first-child {{ flex: 0 0 auto !important; width: auto !important; }}
.st-key-detail_owner button {{ border: none !important; background: transparent !important; padding: 0 !important; min-height: 0 !important; }}
.stApp .st-key-detail_owner button p {{ font-weight: 700; }}
.st-key-detail_facts, .st-key-detail_score, .st-key-detail_area {{
    background: {surface}; border-radius: 22px; padding: 0.9rem 1.1rem; gap: 0.5rem !important;
}}
.apt-fact {{ display: flex; gap: 0.6rem; align-items: flex-start; font-size: 0.88rem; margin-bottom: 0.4rem; }}
.apt-chip {{ display: inline-block; border-radius: 999px; padding: 0.15rem 0.65rem; font-size: 0.76rem; font-weight: 600; margin: 0 0.35rem 0.35rem 0; background: {pale}; }}
.stApp .apt-chip {{ color: {accent}; }}
.stApp .apt-quiet {{ color: {colors['muted_text']}; font-size: 0.8rem; }}
.apt-scorebar {{ height: 0.4rem; border-radius: 99px; background: rgba(122,106,98,0.14); overflow: hidden; }}
.apt-scorebar div {{ height: 100%; border-radius: 99px; background: {accent}; }}
.st-key-detail_cta button {{ background: {accent} !important; border: none !important; border-radius: 18px !important; min-height: 3.2rem; }}
.stApp .st-key-detail_cta button p {{ color: #FFFFFF !important; font-weight: 700; font-size: 1.02rem !important; }}
</style>
""", unsafe_allow_html=True)

# --- photos or illustration -------------------------------------------------
post_photos = queries.get_post_photos(post)
hero_style, art = "", (icons.bowl_icon if is_meal else icons.tub_icon)(size=96, color=accent)
if post_photos and photos.is_real_photo(post_photos[0]):
    hero_style = f"background-image:url('{escape(photos.image_src(post_photos[0], photos.FALLBACK_POST))}');"
    art = ""
st.markdown(
    f'<div class="apt-hero" style="{hero_style}"><span class="apt-hero-tag">{escape(type_label(post))}</span>{art}</div>',
    unsafe_allow_html=True,
)
if len(post_photos) > 1:
    images = "".join(f'<img alt="" src="{escape(photos.image_src(url, photos.FALLBACK_POST))}"/>'
                     for url in post_photos)
    st.markdown(f'<div class="apt-thumbs">{images}</div>', unsafe_allow_html=True)

st.markdown(f'<div class="apt-detail-title">{escape(post["title"])}</div>', unsafe_allow_html=True)

# --- owner -------------------------------------------------------------------
with st.container(key="detail_owner", horizontal=True, vertical_alignment="center", gap="small"):
    st.markdown(avatar_html(owner, size=44), unsafe_allow_html=True, width="content")
    if st.button(owner["name"], key=f"user_link_detail_{owner['id']}"):
        st.session_state["viewed_user_id"] = owner["id"]
        st.switch_page("frontend/pages/public_profile.py")
if post.get("owner_rating"):
    count = post["owner_rating_count"]
    reviews = t("reviews_count_one" if count == 1 else "reviews_count", n=count)
    st.markdown(f'<div class="apt-quiet">{stars_html(post["owner_rating"])} {post["owner_rating"]:.1f} · '
                f'{escape(reviews)}</div>', unsafe_allow_html=True)
else:
    st.markdown(f'<div class="apt-quiet">{escape(t("new_user"))}</div>', unsafe_allow_html=True)

# --- facts -------------------------------------------------------------------
lat, lng = geo.public_coordinates(post["lat"], post["lng"], post["id"])
distance = scoring.haversine_km(user["lat"], user["lng"], lat, lng)
facts = [("clock", time_text(post, now))]
if is_meal:
    facts.append(("seat", t("seats_left", n=post["meal"]["seats_left"])))
facts.append(("pin", format_distance(distance)))
price = float((post.get("food") or post.get("meal") or {}).get("price_eur") or 0)
facts.append(("tag", t("free") if price == 0 else f"{price:.2f} €"))
if not is_meal:
    best_before = post.get("best_before_note") or timefmt.day_time(post["expiry_at"], now)
    facts.append(("check", f"{t('best_before')}: {best_before}"))

with st.container(key="detail_facts"):
    html = "".join(f'<div class="apt-fact">{icons.icon(name, size=17)}<span>{escape(str(text))}</span></div>'
                   for name, text in facts)
    st.markdown(f"<div>{html}</div>", unsafe_allow_html=True)
    text = post.get("bag_description") or post.get("description")
    if text:
        st.markdown(f'<div>{escape(text)}</div>', unsafe_allow_html=True)

    if post["ingredients"]:
        diets = scoring.dish_diets(post["ingredients"])
        chips = "".join(f'<span class="apt-chip">{escape(t(f"diet_{column}"))}</span>'
                        for column, ok in diets.items() if ok)
        names = ", ".join(ingredient["name"] for ingredient in post["ingredients"])
        allergens = [t(f"allergen_{name}") for name in scoring.dish_allergens(post["ingredients"])]
        lines = f'<b>{escape(t("ingredients"))}:</b> {escape(names)}'
        if allergens:
            lines += f'<br><b>{escape(t("contains"))}:</b> {escape(", ".join(allergens))}'
        st.markdown(f'<div>{chips}<div style="font-size:0.85rem;">{lines}</div></div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div><span class="apt-chip">{escape(item_summary([]))}</span></div>', unsafe_allow_html=True)

if not is_own_post and not scoring.is_compatible_with_user(post["ingredients"], user):
    st.warning(t("not_compatible"))

# --- why this match ------------------------------------------------------------
if not is_own_post:
    score, components = scoring.match_score(
        user, owner, post, now,
        owner_rating=post["owner_rating"], owner_rating_count=post["owner_rating_count"],
        community_mean_rating=queries.get_community_mean_rating(),
    )
    with st.container(key="detail_score"):
        render_score_breakdown(score, components, kind)

# --- approximate area ------------------------------------------------------------
with st.container(key="detail_area"):
    st.markdown(f'<div class="apt-detail-heading">{escape(t("approx_area"))}</div>', unsafe_allow_html=True)
    area = folium.Map(location=[lat, lng], zoom_start=15, tiles=None, zoom_control=False,
                      attribution_control=False, dragging=False, scrollWheelZoom=False)
    folium.TileLayer("OpenStreetMap", opacity=0.65).add_to(area)
    # a circle, not a pin: the real place is somewhere inside it
    folium.Circle([lat, lng], radius=geo.MAX_OFFSET_M, color=accent, fill=True, fill_opacity=0.18).add_to(area)
    st_folium(area, key=f"detail_map_{post['id']}", height=170, use_container_width=True, returned_objects=[])
    st.markdown(f'<div class="apt-quiet">{escape(t("area_note"))} &copy; OpenStreetMap contributors</div>',
                unsafe_allow_html=True)

# --- call to action ---------------------------------------------------------------
if is_own_post:
    st.info(t("own_post"))
else:
    conversation = active_conversation(user["id"], post["id"])
    can_request = post["status"] == "open" and not queries.is_past(post, now) and (not is_meal or int(post["meal"]["seats_left"]) > 0)
    label = t("open_chat") if conversation else t("cta_meal" if is_meal else "cta_food")
    with st.container(key="detail_cta"):
        if st.button(label, key="detail_cta_btn", width="stretch",
                     disabled=not (conversation or can_request)):
            if conversation:
                st.session_state["selected_conversation_id"] = conversation["id"]
                st.switch_page("frontend/pages/conversation.py")
            start_request(post["id"], user["id"], now)
