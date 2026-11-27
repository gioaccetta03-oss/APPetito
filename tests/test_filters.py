# -*- coding: utf-8 -*-
from datetime import datetime, timedelta

from frontend import filters


def test_food_expiry_window_excludes_items_expiring_too_late():
    now = datetime(2026, 1, 1, 12, 0, 0)
    soon = {"expiry_at": now + timedelta(hours=5)}
    later = {"expiry_at": now + timedelta(hours=40)}

    values = {"expiry_hours": 6}
    assert filters._passes_food_time_filter(soon, values, now) is True
    assert filters._passes_food_time_filter(later, values, now) is False


def test_food_expiry_window_any_accepts_everything():
    now = datetime(2026, 1, 1, 12, 0, 0)
    far = {"expiry_at": now + timedelta(days=30)}
    assert filters._passes_food_time_filter(far, {"expiry_hours": None}, now) is True


def test_meal_date_filter_today_vs_tomorrow():
    now = datetime(2026, 1, 1, 9, 0, 0)
    today_meal = {"event_at": datetime(2026, 1, 1, 19, 0, 0)}
    tomorrow_meal = {"event_at": datetime(2026, 1, 2, 19, 0, 0)}

    values = {"meal_date_choice": "Today", "meal_time_range": None}
    assert filters._passes_meal_time_filter(today_meal, values, now) is True
    assert filters._passes_meal_time_filter(tomorrow_meal, values, now) is False

    values = {"meal_date_choice": "Tomorrow", "meal_time_range": None}
    assert filters._passes_meal_time_filter(tomorrow_meal, values, now) is True
    assert filters._passes_meal_time_filter(today_meal, values, now) is False


def test_meal_date_filter_this_week_vs_pick_a_date():
    now = datetime(2026, 1, 1, 9, 0, 0)
    in_three_days = {"event_at": datetime(2026, 1, 4, 19, 0, 0)}
    next_month = {"event_at": datetime(2026, 2, 1, 19, 0, 0)}

    values = {"meal_date_choice": "This week", "meal_time_range": None}
    assert filters._passes_meal_time_filter(in_three_days, values, now) is True
    assert filters._passes_meal_time_filter(next_month, values, now) is False

    values = {
        "meal_date_choice": "Pick a date",
        "meal_picked_date": next_month["event_at"].date(),
        "meal_time_range": None,
    }
    assert filters._passes_meal_time_filter(next_month, values, now) is True
    assert filters._passes_meal_time_filter(in_three_days, values, now) is False


def test_meal_time_of_day_filter():
    now = datetime(2026, 1, 1, 9, 0, 0)
    lunch = {"event_at": datetime(2026, 1, 1, 12, 30, 0)}
    late_dinner = {"event_at": datetime(2026, 1, 1, 22, 0, 0)}

    values = {"meal_date_choice": "Any day", "meal_time_range": (11, 14)}
    assert filters._passes_meal_time_filter(lunch, values, now) is True
    assert filters._passes_meal_time_filter(late_dinner, values, now) is False
