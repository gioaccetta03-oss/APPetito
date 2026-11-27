# -*- coding: utf-8 -*-
"""Offer side: pick-up window, photos, allergen notice, status and the forms."""
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from backend import db, queries, scoring, services
from backend.models import INGREDIENTS, MATCHES, POSTS

APP_PY = str(Path(__file__).resolve().parent.parent / "app.py")
NOW = datetime(2026, 11, 27, 12, 0)


@pytest.fixture(autouse=True)
def fresh_store():
    db.reset_demo_store()
    yield
    db.reset_demo_store()


def _named(*names):
    return [row for row in db.get(INGREDIENTS) if row["name"] in names]


def test_allergens_come_from_the_ingredient_flags():
    assert scoring.dish_allergens(_named("Pasta", "Parmesan", "Tomato")) == ["gluten", "lactose"]
    assert scoring.dish_allergens(_named("Tomato", "Basil", "Chili")) == []


def test_a_post_without_ingredients_is_never_assumed_safe():
    assert not scoring.is_compatible_with_user([], {"vegan": "1"})
    assert not scoring.is_compatible_with_user([], {"allergies": "nuts"})
    assert scoring.is_compatible_with_user([], {})


def _food(**overrides):
    values = dict(pickup_start=NOW + timedelta(days=1), pickup_end=NOW + timedelta(days=1, hours=8))
    values.update(overrides)
    return services.create_food_post("1", 48.1, -1.6, "Fridge giveaway", "bag", 1.0, 0,
                                     NOW + timedelta(days=2), {}, now=NOW, **values)


def test_food_post_keeps_window_address_and_photos():
    post = _food(photo_urls=["a.png", "b.png"], address_private=" 3 rue Test ")
    assert post["pickup_end"] == "2026-11-28 20:00:00"
    assert post["address_private"] == "3 rue Test"
    assert post["photo_url"] == "a.png"
    assert queries.get_post_photos(post) == ["a.png", "b.png"]


@pytest.mark.parametrize("start, end", [
    (NOW + timedelta(hours=5), NOW + timedelta(hours=2)),   # ends before it starts
    (NOW - timedelta(hours=5), NOW - timedelta(hours=1)),   # already over
    (NOW + timedelta(hours=1), None),                        # half a window
])
def test_bad_pickup_windows_are_refused(start, end):
    with pytest.raises(services.ServiceError):
        _food(pickup_start=start, pickup_end=end)


def test_offer_status_and_interested_count():
    post = _food()
    detail = queries.get_post_detail(post["id"])
    assert queries.offer_status(detail, [], NOW) == "scheduled"
    assert queries.offer_status(detail, [], NOW + timedelta(days=1)) == "open"
    match, _conversation = services.request_item(post["id"], "2", now=NOW)
    item = [i for i in queries.get_offer_board("1", NOW) if i["post"]["id"] == post["id"]][0]
    assert (item["interested"], len(item["pending"])) == (1, 1)
    services.accept_request(match["id"], now=NOW)
    detail = queries.get_post_detail(post["id"])
    assert queries.offer_status(detail, queries.get_matches_for_post(post["id"]), NOW) == "reserved"


def test_meal_gets_a_type_from_its_hour():
    lunch = services.create_meal_post("1", 48.1, -1.6, "Brunch", "", NOW.replace(hour=13), 2, 0, {}, now=NOW)
    assert lunch["meal_type"] == "lunch"
    with pytest.raises(services.ServiceError):
        services.create_meal_post("1", 48.1, -1.6, "No seats", "", NOW, 0, 0, {}, now=NOW)


def _open(page, **state):
    at = AppTest.from_file(APP_PY, default_timeout=20)
    at.run()
    at.session_state["user_id"] = "1"
    at.session_state["mode"] = "offer"
    for key, value in state.items():
        at.session_state[key] = value
    at.switch_page(f"frontend/pages/{page}.py").run()
    assert not at.exception
    return at


def _click(at, key):
    [b for b in at.button if b.key == key][0].click().run()
    assert not at.exception


@pytest.mark.parametrize("page", ["host_meal", "give_food"])
def test_big_cards_open_the_forms(page):
    at = _open("offer")
    _click(at, f"go_{page}")
    assert any(b.key == ("set_table_btn" if page == "host_meal" else "give_away_btn") for b in at.button)


def test_suggestions_add_chips_and_update_the_allergen_notice():
    at = _open("host_meal")
    _click(at, "suggest_Butter")
    assert at.session_state["meal_ingredients"] == ["Butter"]
    assert any("lactose" in block.value for block in at.markdown)


def test_seat_stepper_stays_at_least_one():
    at = _open("host_meal", meal_seats=2)
    for _ in range(3):
        _click(at, "seats_minus_btn")
    assert at.session_state["meal_seats"] == 1
    _click(at, "seats_plus_btn")
    assert at.session_state["meal_seats"] == 2


def test_hosting_a_meal_publishes_it():
    before = len(db.get(POSTS))
    at = _open("host_meal", meal_day=(datetime.now() + timedelta(days=1)).date())
    at.text_input(key="meal_title").set_value("Risotto night").run()
    _click(at, "set_table_btn")
    posts = db.get(POSTS)
    assert len(posts) == before + 1 and posts[-1]["title"] == "Risotto night"


def test_giving_food_requires_the_sealed_box():
    before = len(db.get(POSTS))
    at = _open("give_food")
    at.text_input(key="food_title").set_value("Yogurts").run()
    _click(at, "give_away_btn")
    assert len(db.get(POSTS)) == before and at.error
    at.checkbox(key="food_sealed").check().run()
    _click(at, "give_away_btn")
    assert len(db.get(POSTS)) == before + 1


def test_offer_home_can_accept_a_request():
    meal = services.create_meal_post("1", 48.1, -1.6, "Soup", "", datetime.now() + timedelta(days=2), 3, 0, {})
    match, _conversation = services.request_item(meal["id"], "3")
    at = _open("offer")
    _click(at, f"accept_{match['id']}")
    assert db.get(MATCHES, {"id": match["id"]})[0]["status"] == "accepted"
