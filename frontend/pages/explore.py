# -*- coding: utf-8 -*-
"""Explore: a filterable, sortable list + map of open posts."""
from datetime import datetime

import pandas as pd
import streamlit as st

from backend import queries, scoring, services
from frontend import session
from frontend.components.post_card import render_post_card

session.require_login()
user = session.get_current_user()
now = datetime.now()

st.title("🔍 Explore")

with st.sidebar:
    st.subheader("Filters")
    default_kind = st.session_state.get("preferred_kind", "food")
    kind_label = st.radio("Type", ["Food", "Meal"], horizontal=True,
                           index=0 if default_kind == "food" else 1)
    kind = "food" if kind_label == "Food" else "meal"

    max_distance_km = st.slider("Max distance (km)", 0.5, 20.0, 10.0)
    max_price = st.slider("Max price (EUR)", 0.0, 20.0, 20.0)
    only_compatible = st.checkbox("Only compatible with my diet", value=True)

    sort_label = "Most urgent" if kind == "food" else "Soonest"
    sort_by = st.selectbox("Sort by", ["Best match", sort_label, "Closest"])

posts = queries.get_feed(kind=kind, status="open", exclude_user_id=user["id"])

rows = []
for post in posts:
    if post is None or post.get("owner") is None:
        continue
    owner = post["owner"]
    price = float((post.get("food") or post.get("meal") or {}).get("price_eur", 0))
    distance_km = scoring.haversine_km(user["lat"], user["lng"], owner["lat"], owner["lng"])

    if distance_km > max_distance_km:
        continue
    if price > max_price:
        continue
    if only_compatible and not scoring.is_compatible_with_user(post["ingredients"], user):
        continue

    score, components = scoring.match_score(user, owner, post, now, owner_rating=post["owner_rating"])
    rows.append({"post": post, "distance_km": distance_km, "score": score, "components": components})

if sort_by == "Best match":
    rows.sort(key=lambda r: r["score"], reverse=True)
elif sort_by == "Closest":
    rows.sort(key=lambda r: r["distance_km"])
else:  # Most urgent / Soonest
    if kind == "food":
        rows.sort(key=lambda r: scoring.expiry_urgency(r["post"]["expiry_at"], now), reverse=True)
    else:
        rows.sort(key=lambda r: scoring.meal_soonness(r["post"]["event_at"], now), reverse=True)

tab_list, tab_map = st.tabs(["📋 List", "🗺️ Map"])

with tab_list:
    if not rows:
        st.info("No posts match your filters right now. Try widening them!")
    for row in rows:
        if render_post_card(row["post"], distance_km=row["distance_km"], score=row["score"]):
            st.session_state["selected_post_id"] = row["post"]["id"]
            services.log_view(user["id"], row["post"]["id"], now=now)
            st.switch_page("frontend/pages/post_detail.py")

with tab_map:
    points = [{"lat": float(row["post"]["owner"]["lat"]), "lon": float(row["post"]["owner"]["lng"])}
              for row in rows]
    points.append({"lat": float(user["lat"]), "lon": float(user["lng"])})
    st.map(pd.DataFrame(points))
