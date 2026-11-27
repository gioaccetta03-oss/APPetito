# -*- coding: utf-8 -*-
import pytest

from streamlit.testing.v1 import AppTest

from backend import queries, services
from frontend import distance, i18n


APP_PY = str(__import__("pathlib").Path(__file__).resolve().parent.parent / "app.py")

def test_update_user_location_changes_coords_and_name():
    updated = services.update_user_location("2", "Villejean", 48.1295, -1.6895)
    assert updated["location_name"] == "Villejean"
    assert queries.get_user("2")["lat"] == 48.1295


def test_update_profile_sets_diet_needs_and_clears_others():
    updated = services.update_profile(
        "2", bio="New bio", interests="chess;running", languages="en",
        diet_needs=["vegan", "nut_free"], allergies="",
    )
    assert updated["bio"] == "New bio"
    assert updated["vegan"] == "1"
    assert updated["nut_free"] == "1"
    assert updated["vegetarian"] == "0"  # was 1 in the seed data, now cleared


def test_i18n_falls_back_to_english_for_missing_key():
    assert i18n.t("app_name") == "APPetito"


def test_i18n_formats_placeholders():
    assert "Luca" in i18n.t("welcome_greeting", name="Luca")


def test_format_distance_buckets_without_session_state(monkeypatch):
    import streamlit as st
    monkeypatch.setattr(st, "session_state", {"privacy_approx_distance": True})
    assert distance.format_distance(0.5) == "< 1 km"
    assert distance.format_distance(2.0) == "1-3 km"
    assert distance.format_distance(12.0) == "10+ km"


def test_format_distance_exact_when_privacy_off(monkeypatch):
    import streamlit as st
    monkeypatch.setattr(st, "session_state", {"privacy_approx_distance": False})
    assert distance.format_distance(2.345) == "2.3 km"


@pytest.mark.parametrize("key, value", [
    ("colorblind_theme", True), ("dark_mode", True), ("language", "it"),
    ("privacy_approx_distance", False), ("demo_bot_enabled", False),
])
def test_settings_still_apply_after_leaving_the_settings_page(key, value):
    at = AppTest.from_file(APP_PY, default_timeout=20)
    at.run()
    at.session_state["user_id"] = "1"
    at.session_state["mode"] = "seek"
    at.switch_page("frontend/pages/settings.py").run()
    widgets = at.selectbox if key == "language" else at.toggle
    widgets(key=key).set_value(value).run()
    for page in ("messages", "feed", "profile"):
        at.switch_page(f"frontend/pages/{page}.py").run()
        assert not at.exception
    assert at.session_state[key] == value

