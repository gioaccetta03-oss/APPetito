# -*- coding: utf-8 -*-
"""Service-layer tests, running against the demo CSV data (no Supabase needed)."""
from datetime import datetime

import pytest

from backend import queries, services
from backend.models import MATCH_ACCEPTED, STATUS_MATCHED, STATUS_OPEN


def test_reserve_food_accepts_match_and_closes_post():
    match = services.reserve_food("3", user_id="5")  # "Unopened bag of rice", open
    assert match["status"] == MATCH_ACCEPTED
    assert queries.get_post("3")["status"] == STATUS_MATCHED


def test_reserve_food_rejects_unavailable_post():
    with pytest.raises(services.ServiceError):
        services.reserve_food("2", user_id="5")  # already "closed"


def test_reserve_food_rejects_own_post():
    with pytest.raises(services.ServiceError):
        services.reserve_food("3", user_id="3")  # post 3 belongs to user 3


def test_request_seat_rejects_own_meal():
    with pytest.raises(services.ServiceError):
        services.request_seat("15", user_id="9")  # post 15 belongs to user 9


def test_request_seat_then_accept_decrements_seats():
    post_id = "15"  # "Vegetarian potluck", seats_total 6, seats_left 6, event 2026-11-28 19:30
    match = services.request_seat(post_id, user_id="1", now=datetime(2026, 11, 27, 10, 0, 0))

    accepted = services.accept_request(match["id"], now=datetime(2026, 11, 27, 11, 0, 0))

    assert accepted["status"] == MATCH_ACCEPTED
    meal = queries.get_post_detail(post_id)["meal"]
    assert int(meal["seats_left"]) == 5
    assert queries.get_post(post_id)["status"] == STATUS_OPEN  # still has seats left


def test_accept_request_fails_after_deadline():
    post_id = "15"  # event_at 2026-11-28 19:30:00
    match = services.request_seat(post_id, user_id="1", now=datetime(2026, 11, 27, 5, 0, 0))

    # Both rules are broken here: more than 12h after the request, and less
    # than 6h before the meal.
    with pytest.raises(services.ServiceError):
        services.accept_request(match["id"], now=datetime(2026, 11, 28, 20, 0, 0))


def test_last_seat_closes_the_post():
    post_id = "13"  # "Sunday dinner at mine", seats_total 4, seats_left 2 (2 already accepted)
    match = services.request_seat(post_id, user_id="9", now=datetime(2026, 11, 27, 9, 0, 0))

    services.accept_request(match["id"], now=datetime(2026, 11, 27, 10, 0, 0))

    meal = queries.get_post_detail(post_id)["meal"]
    assert int(meal["seats_left"]) == 1
    assert queries.get_post(post_id)["status"] == STATUS_OPEN

    match2 = services.request_seat(post_id, user_id="10", now=datetime(2026, 11, 27, 9, 0, 0))
    services.accept_request(match2["id"], now=datetime(2026, 11, 27, 10, 0, 0))

    meal = queries.get_post_detail(post_id)["meal"]
    assert int(meal["seats_left"]) == 0
    assert queries.get_post(post_id)["status"] == STATUS_MATCHED
