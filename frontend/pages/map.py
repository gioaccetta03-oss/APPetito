# -*- coding: utf-8 -*-
"""Map: full-screen light map with a floating search bar and pills, one pin per
offer and a card for the tapped pin.

Pins are drawn at approximate positions only (backend/geo.py).
"""
from datetime import datetime
from html import escape

import folium
import streamlit as st
from streamlit_folium import st_folium

from backend import geo
from frontend import filters, icons, photos, session
from frontend.components.header import header
from frontend.components.map_pins import offer_pin, selected_id_from_tooltip, user_dot
from frontend.components.post_card import open_detail, time_text, type_label
from frontend.components.stars import stars_html
from frontend.distance import format_distance
from frontend.i18n import t
from frontend.theme import FONT_DISPLAY, PHONE_WIDTH, active_colors

MAP_HEIGHT = 795  # a phone screen (844) minus the bottom bar
KIND_BY_CATEGORY = {"food": "food", "meal": "meal"}  # anything else = both

session.require_login()
user = session.get_current_user()
if st.session_state.get("mode") != "seek":
    header(t("nav_map"), back_to="frontend/pages/welcome.py", user=user)
    st.info(t("choose_mode"))
    st.page_link("frontend/pages/welcome.py", label=t("go_welcome"))
    st.stop()

now = datetime.now()
colors = active_colors()
dark = st.session_state.get("dark_mode", False)
surface = "#2b2b2b" if dark else colors["white"]
ink = "#eaeaea" if dark else colors["dark_text"]
search_icon = icons.data_uri("search", color=colors["muted_text"])

st.markdown(f"""
<style>
.stApp .block-container {{ padding: 0 !important; }}
.stApp [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] {{ gap: 0 !important; }}
.st-key-mapfloat, .st-key-mapcard {{
    position: fixed !important; left: 50%; transform: translateX(-50%);
    width: 100% !important; max-width: {PHONE_WIDTH}; z-index: 1000;
}}
.st-key-mapfloat {{ top: 0; padding: 0.9rem 1rem 0 1rem; gap: 0.55rem !important; pointer-events: none; }}
.st-key-mapfloat button, .st-key-mapfloat input, .st-key-mapfloat [data-testid="stTextInput"] {{ pointer-events: auto; }}
.st-key-mapfloat [data-testid="stTextInputRootElement"] {{
    border: none !important; border-radius: 999px !important; height: 2.9rem;
    background: {surface} url("{search_icon}") no-repeat 0.95rem center / 1.15rem !important;
    box-shadow: 0 4px 14px rgba(43,32,28,0.16); padding-left: 2.1rem;
}}
.st-key-mapfloat [data-testid="stTextInputRootElement"] * {{ background: transparent !important; border: none !important; }}
.st-key-mappills {{ flex-wrap: nowrap !important; align-items: center; }}
.st-key-mappills > div:has(> .st-key-mapkinds) {{ flex: 1 1 0 !important; min-width: 0 !important; }}
.st-key-mapkinds [role="radiogroup"] {{
    flex-wrap: nowrap !important; overflow-x: auto; scrollbar-width: none; gap: 0.4rem !important;
}}
.st-key-mapkinds button, .st-key-mappills [data-testid="stPopover"] button {{
    border-radius: 999px !important; background: {surface} !important; border: none !important;
    box-shadow: 0 3px 10px rgba(43,32,28,0.14); padding: 0.35rem 0.75rem !important; flex: 0 0 auto !important;
}}
.stApp .st-key-mapkinds button p {{ font-weight: 600; font-size: 0.82rem !important; white-space: nowrap; }}
.stApp .st-key-mapkinds button[aria-checked="true"] {{ background: {colors['dark_text']} !important; }}
.stApp .st-key-mapkinds button[aria-checked="true"] p {{ color: #FFFFFF !important; }}
.st-key-mapkinds button:nth-of-type(2) p::before, .st-key-mapkinds button:nth-of-type(3) p::before {{
    content: ""; display: inline-block; width: 0.65rem; height: 0.65rem; border-radius: 50%; margin-right: 0.35rem;
}}
.st-key-mapkinds button:nth-of-type(2) p::before {{ background: {colors['leaf']}; }}
.st-key-mapkinds button:nth-of-type(3) p::before {{ background: {colors['tomato']}; }}
.st-key-mapcanvas iframe {{ display: block; }}
.map-credit {{
    display: table; margin-left: auto; background: rgba(255,255,255,0.8); border-radius: 8px;
    padding: 0 0.4rem; font-size: 0.6rem; color: {colors['muted_text']};
}}
.st-key-mapcard {{ bottom: calc(4rem + env(safe-area-inset-bottom, 0px)); padding: 0 1rem; gap: 0 !important; }}
.st-key-mapcard [data-testid="stMarkdownContainer"] {{ margin-bottom: 0 !important; }}
.st-key-mapcard [class*="st-key-mapopen"] {{
    position: absolute !important; inset: 0; width: 100% !important; height: 100% !important; z-index: 2;
}}
.st-key-mapcard > div:has(> [class*="st-key-mapopen"]) {{ position: absolute !important; inset: 0; }}
.st-key-mapcard [class*="st-key-mapopen"] div, .st-key-mapcard [class*="st-key-mapopen"] button {{
    width: 100% !important; height: 100% !important;
}}
.st-key-mapcard button {{ opacity: 0; cursor: pointer; }}
.st-key-mapcard button:focus-visible {{ opacity: 0.25; }}
.apt-mapcard {{
    display: flex; gap: 0.8rem; align-items: center; background: {surface}; border-radius: 22px;
    padding: 0.75rem; box-shadow: 0 6px 22px rgba(43,32,28,0.2);
}}
.apt-mapthumb {{
    flex: 0 0 4.2rem; height: 4.2rem; border-radius: 16px; display: flex; align-items: center; justify-content: center;
}}
</style>
""", unsafe_allow_html=True)


def _search_box():
    st.text_input(t("search_area"), key="map_search", placeholder=t("search_area"),
                  label_visibility="collapsed")


def _pick_kind():
    choice = st.session_state.get("map_kind") or "for_you"
    st.session_state["feed_category"] = choice  # same choice on the Feed


category = st.session_state.get("feed_category") or "for_you"
st.session_state["map_kind"] = category if category in KIND_BY_CATEGORY else "for_you"

with st.container(key="mapfloat"):
    header("", user=user, title_widget=_search_box)
    with st.container(key="mappills", horizontal=True, gap="small"):
        with st.container(key="mapkinds"):
            st.pills("kind", ["for_you", "meal", "food"], key="map_kind", on_change=_pick_kind,
                     format_func=lambda value: t({"for_you": "map_all", "meal": "map_meals",
                                                  "food": "map_food"}[value]),
                     label_visibility="collapsed")
        with st.container(key="filterslot", width="content"):
            filter_values = filters.render_filters(KIND_BY_CATEGORY.get(category, "both"), compact=True)
    # required by the map tiles' licence
    st.markdown(f'<div class="map-credit">{escape(t("approx_area"))} &middot; &copy; OpenStreetMap contributors</div>',
                unsafe_allow_html=True)

rows = [row for row in filters.compute_rows(user, filter_values, now)
        if filters.matches_search(row["post"], st.session_state.get("map_search"))]
rows_by_id = {str(row["post"]["id"]): row for row in rows}

selected_id = str(st.session_state.get("map_selected") or "")
if selected_id not in rows_by_id:
    selected_id = ""

# The base map never changes, so tapping a pin doesn't reset zoom or position;
# only the marker layer below is swapped.
base_map = folium.Map(location=[float(user["lat"]), float(user["lng"])], zoom_start=15,
                      tiles=None, zoom_control=False, attribution_control=False)
# Standard OpenStreetMap tiles need no key; faded so they look light and the
# pins stand out. The credit is shown under the pills.
folium.TileLayer("OpenStreetMap", opacity=0.65).add_to(base_map)
layer = folium.FeatureGroup(name="offers")
user_dot(float(user["lat"]), float(user["lng"]), layer)
for post_id, row in rows_by_id.items():
    post = row["post"]
    lat, lng = geo.public_coordinates(post["lat"], post["lng"], post_id)
    offer_pin(lat, lng, post, layer, selected=post_id == selected_id)

with st.container(key="mapcanvas"):
    result = st_folium(base_map, feature_group_to_add=layer, key="offer_map", height=MAP_HEIGHT,
                       use_container_width=True, returned_objects=["last_object_clicked_tooltip"])

clicked_id = selected_id_from_tooltip((result or {}).get("last_object_clicked_tooltip"))
if clicked_id and clicked_id in rows_by_id and clicked_id != st.session_state.get("map_selected"):
    st.session_state["map_selected"] = clicked_id
    st.rerun()

with st.container(key="mapcard"):
    if selected_id:
        row = rows_by_id[selected_id]
        post = row["post"]
        kind = post["kind"]
        art_color = colors["leaf"] if kind == "meal" else colors["tomato"]
        tile = colors["pale_green"] if kind == "meal" else colors["pale_red"]
        art = (icons.bowl_icon if kind == "meal" else icons.tub_icon)(size=44, color=art_color)
        if photos.is_real_photo(post.get("photo_url")):
            src = escape(photos.image_src(post["photo_url"], photos.FALLBACK_POST))
            art = f'<img alt="" src="{src}" style="width:100%;height:100%;object-fit:cover;border-radius:16px;"/>'
        details = [time_text(post, now)]
        if kind == "meal":
            details.append(t("seats_short", n=post["meal"]["seats_left"]))
        if post.get("owner_rating"):
            rating = f'{stars_html(post["owner_rating"], size=13)} {post["owner_rating"]:.1f} · '
        else:
            rating = ""
        kicker = f'{type_label(post).upper()} · {format_distance(row["distance_km"])}'
        st.markdown(
            f'<div class="apt-mapcard"><div class="apt-mapthumb" style="background:{tile}">{art}</div>'
            f'<div style="min-width:0;">'
            f'<div style="color:{art_color};font-weight:700;font-size:0.74rem;">{escape(kicker)}</div>'
            f'<div style="font-family:{FONT_DISPLAY};font-weight:700;font-size:1.05rem;line-height:1.25;'
            f'color:{ink};">{escape(post["title"])}</div>'
            f'<div style="font-size:0.8rem;color:{colors["muted_text"]};">{rating}'
            f'{escape(" · ".join(details))}</div></div></div>',
            unsafe_allow_html=True,
        )
        if st.button(t("view_details"), key=f"mapopen_{selected_id}"):
            open_detail(user, post, now)
    else:
        hint = t("map_pin_hint") if rows else t("map_empty")
        st.markdown(
            f'<div class="apt-mapcard" style="justify-content:center;font-size:0.85rem;color:{ink};">'
            f'{escape(hint)}</div>', unsafe_allow_html=True,
        )
