# -*- coding: utf-8 -*-
"""Map: approximate coordinates, search, pin ids and filter sync."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from backend import db, geo, scoring
from frontend.components.map_pins import selected_id_from_tooltip
from frontend.filters import matches_search

APP_PY = str(Path(__file__).resolve().parent.parent / "app.py")


@pytest.mark.parametrize("post_id", range(1, 60))
def test_public_coordinates_are_150_to_300_metres_away(post_id):
    lat, lng = geo.public_coordinates(48.1173, -1.6778, post_id)
    metres = scoring.haversine_km(48.1173, -1.6778, lat, lng) * 1000
    assert 149 <= metres <= 301


def test_public_coordinates_are_stable_and_differ_between_posts():
    first = geo.public_coordinates("48.1173", "-1.6778", "7")
    assert first == geo.public_coordinates(48.1173, -1.6778, 7)
    assert first != geo.public_coordinates(48.1173, -1.6778, 8)


def test_search_matches_title_ingredient_or_owner():
    post = {"title": "Pasta night", "owner": {"name": "Marco Rossi"}, "ingredients": [{"name": "Basil"}]}
    for query in ("", "PASTA", "basil", "marco"):
        assert matches_search(post, query)
    assert not matches_search(post, "curry")


def test_post_id_is_read_from_a_marker_tooltip():
    assert selected_id_from_tooltip("Soup #3 portions #12") == "12"
    assert selected_id_from_tooltip(None) is None
    assert selected_id_from_tooltip("no id here") is None


def _app():
    db.reset_demo_store()
    at = AppTest.from_file(APP_PY, default_timeout=20)
    at.run()
    at.session_state["user_id"] = "1"
    at.session_state["mode"] = "seek"
    return at


def test_selected_pin_shows_a_card_that_opens_the_post():
    at = _app()
    at.session_state["filter_only_compatible"] = False
    at.session_state["map_selected"] = "13"
    at.switch_page("frontend/pages/map.py").run()
    assert not at.exception
    buttons = [b for b in at.button if b.key == "mapopen_13"]
    assert buttons
    buttons[0].click().run()
    assert at.session_state["selected_post_id"] == "13"


def test_category_and_filters_survive_switching_between_feed_and_map():
    at = _app()
    at.session_state["feed_category"] = "meal"
    at.session_state["filter_max_distance"] = 3.0
    for page in ("feed", "map", "messages", "map", "feed"):
        at.switch_page(f"frontend/pages/{page}.py").run()
        assert not at.exception
    assert at.session_state["feed_category"] == "meal"
    assert at.session_state["filter_max_distance"] == 3.0
