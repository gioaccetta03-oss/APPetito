# -*- coding: utf-8 -*-
"""My Network: the people a student has actually shared food or a meal with.

Everything here is computed from matches/reviews/posts (backend/queries.py's
get_connections(), which shares its per-match CO2 logic with
user_total_impact() -- see CLAUDE.md) -- no number in this file is
hard-coded.
"""
from html import escape

import streamlit as st

from backend import queries
from frontend.components.avatar import avatar_html
from frontend.components.network_graph import render_ego_graph
from frontend.components.stars import stars_html
from frontend.i18n import t
from frontend.theme import FONT_DISPLAY, active_colors

MAX_CARDS_SHOWN = 8


def _css():
    colors = active_colors()
    dark = st.session_state.get("dark_mode", False)
    surface = "#2b2b2b" if dark else colors["white"]
    muted = colors["muted_text"]
    st.markdown(f"""
    <style>
    .apt-network-title {{ font-family: {FONT_DISPLAY}; font-weight: 700; font-size: 1.1rem; margin: 0.3rem 0 0.5rem; }}
    .apt-network-stats {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.45rem; margin-bottom: 0.7rem; }}
    .apt-network-stats .apt-net-tile {{ background: {surface}; border-radius: 16px; padding: 0.6rem 0.2rem; text-align: center; }}
    .stApp .apt-network-stats .apt-net-tile b {{ display: block; font-family: {FONT_DISPLAY}; font-size: 1.05rem; }}
    .stApp .apt-network-stats .apt-net-tile span {{ color: {muted}; font-size: 0.64rem; line-height: 1.2; }}

    .apt-network-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 0.6rem; }}
    .apt-network-card {{
        background: {surface}; border-radius: 20px; padding: 0.9rem 0.7rem; text-align: center;
        box-shadow: 0 2px 10px rgba(43,32,28,0.08); transition: transform 0.15s ease-out, box-shadow 0.15s ease-out;
    }}
    .apt-network-card:hover {{ transform: translateY(-3px); box-shadow: 0 6px 16px rgba(43,32,28,0.14); }}
    .apt-network-card .apt-net-avatar {{ display: flex; justify-content: center; margin-bottom: 0.4rem; }}
    .stApp .apt-network-card .apt-net-name {{ font-weight: 700; font-size: 0.88rem; }}
    .stApp .apt-network-card .apt-net-muted {{ color: {muted}; font-size: 0.7rem; }}
    .apt-network-card .apt-net-stars {{ margin: 0.15rem 0; }}
    .apt-network-card .apt-net-badge {{
        display: inline-block; margin-top: 0.35rem; background: {colors['pale_green']}; color: {colors['leaf']};
        border-radius: 999px; padding: 0.2rem 0.6rem; font-size: 0.68rem; font-weight: 700;
    }}
    .apt-network-card .apt-net-chip {{
        display: inline-block; margin: 0.3rem 0.15rem 0 0.15rem; background: rgba(122,106,98,0.13);
        color: {muted}; border-radius: 999px; padding: 0.15rem 0.5rem; font-size: 0.64rem;
    }}
    </style>
    """, unsafe_allow_html=True)


def render_network(user):
    """Call on the user's own profile. `user` is the logged-in user."""
    network = queries.get_network(user["id"])
    connections = network["direct"]
    _css()
    st.markdown(f'<div class="apt-network-title">{escape(t("my_network"))}</div>', unsafe_allow_html=True)

    exchanges_total = sum(c["exchanges"] for c in connections)
    co2_total = sum(c["co2_kg"] for c in connections)
    rating, _count = queries.get_user_rating_stats(user["id"])
    tiles = [
        (len(connections), "network_connections"),
        (exchanges_total, "network_shared"),
        (f"{co2_total:.1f} kg", "co2_saved"),
        (f"{rating:.1f}" if rating else "—", "network_avg_rating"),
    ]
    html = "".join(f'<div class="apt-net-tile"><b>{v}</b><span>{escape(t(k))}</span></div>' for v, k in tiles)
    st.markdown(f'<div class="apt-network-stats">{html}</div>', unsafe_allow_html=True)

    if not connections:
        st.info(t("no_connections"))
        return

    render_ego_graph(user, network)
    if network["second_degree"]:
        st.caption(t("second_degree_note"))

    cards = []
    for connection in connections[:MAX_CARDS_SHOWN]:
        other = connection["user"]
        stars = f'<div class="apt-net-stars">{stars_html(connection["rating"], size=12)}</div>' if connection["rating"] else ""
        chips = "".join(f'<span class="apt-net-chip">{escape(tag)}</span>'
                        for tag in connection["shared_interests"][:2])
        exchanges_key = "exchanges_count_one" if connection["exchanges"] == 1 else "exchanges_count"
        cards.append(
            f'<div class="apt-network-card">'
            f'<div class="apt-net-avatar">{avatar_html(other, size=56)}</div>'
            f'<div class="apt-net-name">{escape(other["name"].split()[0])}</div>'
            f'<div class="apt-net-muted">{escape(other.get("university") or "")} '
            f'· {connection["distance_km"]:.1f} km</div>'
            f'{stars}'
            f'<div class="apt-net-badge">\U0001f331 {connection["co2_kg"]:.1f} kg {escape(t("together"))}</div>'
            f'<div class="apt-net-muted" style="margin-top:0.3rem;">{escape(t(exchanges_key, n=connection["exchanges"]))}</div>'
            f'<div class="apt-net-muted">{escape(t("last_shared", title=connection["last_title"] or ""))}</div>'
            f'<div>{chips}</div>'
            f'</div>'
        )
    with st.expander(t("see_all_connections")):
        st.markdown(f'<div class="apt-network-grid">{"".join(cards)}</div>', unsafe_allow_html=True)
