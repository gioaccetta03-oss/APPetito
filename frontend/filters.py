# -*- coding: utf-8 -*-
"""Shared filter sidebar + matching/sorting logic for Feed and Map.

Both pages render the same filter widgets (same session_state keys, so a
choice made on one page is still there when you switch to the other) and
feed the result into the same scoring logic.
"""
from datetime import timedelta

import streamlit as st

from backend import queries, scoring
from frontend import photos
from frontend.i18n import t

EXPIRY_WINDOWS = {"6h": 6, "12h": 12, "24h": 24, "48h": 48, "Any": None}
MEAL_DATE_CHOICES = ["Any day", "Today", "Tomorrow", "This week", "Pick a date"]


# Widget values that must outlive their page (Feed/Map filters, Settings). Streamlit forgets the state of a widget
# that isn't drawn during a run, so app.py re-asserts these on every run.
SHARED_KEYS = [
    "filter_max_distance", "filter_max_price", "filter_only_compatible", "filter_sort_by",
    "filter_expiry_window", "filter_meal_date", "filter_meal_picked_date",
    "filter_meal_time_range", "feed_category", "map_search",
    # Settings: these apply to every page, long after Settings is left
    "colorblind_theme", "dark_mode", "language", "privacy_approx_distance",
    "notifications_enabled", "demo_bot_enabled",
]


def keep_filter_state():
    """Call once per run, before the page runs."""
    for key in SHARED_KEYS:
        if key in st.session_state:
            st.session_state[key] = st.session_state[key]


def matches_search(post, query):
    """Case-insensitive search over title, ingredients and the owner's name."""
    query = (query or "").strip().lower()
    if not query:
        return True
    texts = [post["title"], post["owner"]["name"]]
    texts += [ingredient["name"] for ingredient in post["ingredients"]]
    return any(query in str(text).lower() for text in texts)


def render_filters(default_kind, compact=False):
    """The category pill row no longer lives here (see feed.py) -- this is
    just the "Filters" popover: distance, price, diet, timing and sort.
    `default_kind` still picks which timing controls show (food vs meal)."""
    kind = default_kind

    label = ":material/tune:" if compact else f":material/tune: {t('filters')}"
    with st.popover(label, help=t("filters")):
        st.session_state.setdefault("filter_max_distance", 10.0)
        st.session_state.setdefault("filter_max_price", 20.0)
        st.session_state.setdefault("filter_only_compatible", True)
        st.session_state.setdefault("filter_meal_time_range", (11, 23))
        st.session_state.setdefault("filter_expiry_window", "Any")
        max_distance_km = st.slider("Max distance (km)", 0.5, 20.0, key="filter_max_distance")
        max_price = st.slider("Max price (EUR)", 0.0, 20.0, key="filter_max_price")
        only_compatible = st.checkbox("Only compatible with my diet", key="filter_only_compatible")

        st.markdown("**Timing**")
        expiry_hours = None
        meal_date_choice = None
        meal_picked_date = None
        meal_time_range = None
        if kind == "food":
            expiry_label = st.selectbox("Expires within", list(EXPIRY_WINDOWS),
                                         key="filter_expiry_window")
            expiry_hours = EXPIRY_WINDOWS[expiry_label]
        elif kind == "meal":
            meal_date_choice = st.selectbox("When", MEAL_DATE_CHOICES, key="filter_meal_date")
            if meal_date_choice == "Pick a date":
                meal_picked_date = st.date_input("Date", key="filter_meal_picked_date")
            meal_time_range = st.slider("Time of day", 11, 23, key="filter_meal_time_range",
                                         format="%d:00")

        sort_options = ["Best match", "Closest"]
        if kind == "food":
            sort_options.insert(1, "Most urgent")
        elif kind == "meal":
            sort_options.insert(1, "Soonest")
        if st.session_state.get("filter_sort_by") not in sort_options:
            st.session_state["filter_sort_by"] = "Best match"  # the kind/pill changed under it
        sort_by = st.selectbox("Sort by", sort_options, key="filter_sort_by")

    values = {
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
    if not compact:
        render_active_chips(values)
    return values


def render_active_chips(values):
    """Small removable chips for filters that aren't at their wide-open default."""
    max_distance_km, max_price = values["max_distance_km"], values["max_price"]
    only_compatible = values["only_compatible"]
    chips = []
    if only_compatible:
        chips.append(("Diet-compatible only", "filter_only_compatible", False))
    if max_distance_km < 10.0:
        chips.append((f"< {max_distance_km:.1f} km", "filter_max_distance", 10.0))
    if max_price < 20.0:
        chips.append((f"< {max_price:.0f} EUR", "filter_max_price", 20.0))
    if not chips:
        return
    with st.container(key="filter_chips", horizontal=True, gap="small"):
        for label, key, reset_value in chips:
            # a callback: widget state may only be set before its widget is drawn
            st.button(f"{label} \u2715", key=f"chip_{key}", on_click=_reset_filter, args=(key, reset_value))


def _reset_filter(key, value):
    st.session_state[key] = value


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
    """Open posts (excluding the user's own), filtered and sorted per `filter_values`.
    `filter_values["kind"]` of "both" (the "For you" pill) includes food and meals."""
    kind = filter_values["kind"]
    posts = queries.get_feed(kind=None if kind == "both" else kind, status="open",
                              exclude_user_id=user["id"])
    community_mean_rating = queries.get_community_mean_rating()

    rows = []
    for post in posts:
        if post is None or post.get("owner") is None or queries.is_past(post, now):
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
        # A real dish photo breaks a near-tie: same match quality, but one gives
        # you a better idea of what you're actually getting.
        rows.sort(key=lambda r: (r["score"], photos.is_real_photo(r["post"].get("photo_url"))), reverse=True)
    elif sort_by == "Closest":
        rows.sort(key=lambda r: r["distance_km"])
    else:  # "Most urgent" (food) / "Soonest" (meal)
        if filter_values["kind"] == "food":
            rows.sort(key=lambda r: scoring.expiry_urgency(r["post"]["expiry_at"], now), reverse=True)
        else:
            rows.sort(key=lambda r: scoring.meal_soonness(r["post"]["event_at"], now), reverse=True)
    return rows
