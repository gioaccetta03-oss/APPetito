# -*- coding: utf-8 -*-
from backend import queries, services
from frontend import distance, i18n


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
