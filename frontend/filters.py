# -*- coding: utf-8 -*-
"""Shared filter sidebar + matching/sorting logic for Feed and Map.

Both pages render the same filter widgets (same session_state keys, so a
choice made on one page is still there when you switch to the other) and
feed the result into the same scoring logic.
"""
import streamlit as st

from backend import queries, scoring


def render_filters(default_kind):
    with st.sidebar:
        st.subheader("Filters")
        kind_label = st.radio("Type", ["Food", "Meal"], horizontal=True,
                               index=0 if default_kind == "food" else 1,
                               key="filter_kind_label")
        kind = "food" if kind_label == "Food" else "meal"

        max_distance_km = st.slider("Max distance (km)", 0.5, 20.0, 10.0, key="filter_max_distance")
        max_price = st.slider("Max price (EUR)", 0.0, 20.0, 20.0, key="filter_max_price")
        only_compatible = st.checkbox("Only compatible with my diet", value=True, key="filter_only_compatible")

        sort_label = "Most urgent" if kind == "food" else "Soonest"
        sort_by = st.selectbox("Sort by", ["Best match", sort_label, "Closest"], key="filter_sort_by")

    return {
        "kind": kind,
        "max_distance_km": max_distance_km,
        "max_price": max_price,
        "only_compatible": only_compatible,
        "sort_by": sort_by,
    }


def compute_rows(user, filter_values, now):
    """Open posts (excluding the user's own), filtered and sorted per `filter_values`."""
    posts = queries.get_feed(kind=filter_values["kind"], status="open", exclude_user_id=user["id"])

    rows = []
    for post in posts:
        if post is None or post.get("owner") is None:
            continue
        owner = post["owner"]
        price = float((post.get("food") or post.get("meal") or {}).get("price_eur", 0))
        distance_km = scoring.haversine_km(user["lat"], user["lng"], owner["lat"], owner["lng"])

        if distance_km > filter_values["max_distance_km"]:
            continue
        if price > filter_values["max_price"]:
            continue
        if filter_values["only_compatible"] and not scoring.is_compatible_with_user(post["ingredients"], user):
            continue

        score, components = scoring.match_score(user, owner, post, now, owner_rating=post["owner_rating"])
        rows.append({"post": post, "distance_km": distance_km, "score": score, "components": components})

    sort_by = filter_values["sort_by"]
    if sort_by == "Best match":
        rows.sort(key=lambda r: r["score"], reverse=True)
    elif sort_by == "Closest":
        rows.sort(key=lambda r: r["distance_km"])
    else:  # "Most urgent" (food) / "Soonest" (meal)
        if filter_values["kind"] == "food":
            rows.sort(key=lambda r: scoring.expiry_urgency(r["post"]["expiry_at"], now), reverse=True)
        else:
            rows.sort(key=lambda r: scoring.meal_soonness(r["post"]["event_at"], now), reverse=True)
    return rows
