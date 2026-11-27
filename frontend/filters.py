# -*- coding: utf-8 -*-
"""Shared filter sidebar + matching/sorting logic for Feed and Map.

Both pages render the same filter widgets (same session_state keys, so a
choice made on one page is still there when you switch to the other) and
feed the result into the same scoring logic.
"""
from datetime import timedelta

import streamlit as st

from backend import queries, scoring

EXPIRY_WINDOWS = {"6h": 6, "12h": 12, "24h": 24, "48h": 48, "Any": None}
MEAL_DATE_CHOICES = ["Any day", "Today", "Tomorrow", "This week", "Pick a date"]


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

        st.markdown("**Timing**")
        expiry_hours = None
        meal_date_choice = None
        meal_picked_date = None
        meal_time_range = None
        if kind == "food":
            expiry_label = st.selectbox("Expires within", list(EXPIRY_WINDOWS), index=4,
                                         key="filter_expiry_window")
            expiry_hours = EXPIRY_WINDOWS[expiry_label]
        else:
            meal_date_choice = st.selectbox("When", MEAL_DATE_CHOICES, key="filter_meal_date")
            if meal_date_choice == "Pick a date":
                meal_picked_date = st.date_input("Date", key="filter_meal_picked_date")
            meal_time_range = st.slider("Time of day", 11, 23, (11, 23), key="filter_meal_time_range",
                                         format="%d:00")

        sort_label = "Most urgent" if kind == "food" else "Soonest"
        sort_by = st.selectbox("Sort by", ["Best match", sort_label, "Closest"], key="filter_sort_by")

    return {
        "kind": kind,
        "max_distance_km": max_distance_km,
        "max_price": max_price,
        "only_compatible": only_compatible,
        "sort_by": sort_by,
        "expiry_hours": expiry_hours,
        "meal_date_choice": meal_date_choice,
        "meal_picked_date": meal_picked_date,
        "meal_time_range": meal_time_range,
    }


def _passes_food_time_filter(post, filter_values, now):
    expiry_hours = filter_values.get("expiry_hours")
    if expiry_hours is None:
        return True
    return post["expiry_at"] <= now + timedelta(hours=expiry_hours)


def _passes_meal_time_filter(post, filter_values, now):
    event_date = post["event_at"].date()
    choice = filter_values.get("meal_date_choice")
    if choice == "Today" and event_date != now.date():
        return False
    if choice == "Tomorrow" and event_date != now.date() + timedelta(days=1):
        return False
    if choice == "This week" and not (now.date() <= event_date <= now.date() + timedelta(days=7)):
        return False
    if choice == "Pick a date":
        picked_date = filter_values.get("meal_picked_date")
        if picked_date and event_date != picked_date:
            return False

    time_range = filter_values.get("meal_time_range")
    if time_range:
        start_hour, end_hour = time_range
        event_hour = post["event_at"].hour + post["event_at"].minute / 60
        if not (start_hour <= event_hour <= end_hour):
            return False
    return True


def compute_rows(user, filter_values, now):
    """Open posts (excluding the user's own), filtered and sorted per `filter_values`."""
    posts = queries.get_feed(kind=filter_values["kind"], status="open", exclude_user_id=user["id"])
    community_mean_rating = queries.get_community_mean_rating()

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
        if filter_values["kind"] == "food" and not _passes_food_time_filter(post, filter_values, now):
            continue
        if filter_values["kind"] == "meal" and not _passes_meal_time_filter(post, filter_values, now):
            continue

        score, components = scoring.match_score(
            user, owner, post, now,
            owner_rating=post["owner_rating"], owner_rating_count=post["owner_rating_count"],
            community_mean_rating=community_mean_rating,
        )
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
