# -*- coding: utf-8 -*-
"""Profile: follow, direct messages, stats, photos and the two layouts."""
from datetime import datetime
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from backend import db, queries, services
from backend.models import CONVERSATIONS, MATCHES

APP_PY = str(Path(__file__).resolve().parent.parent / "app.py")
NOW = datetime(2026, 11, 27, 12, 0)


@pytest.fixture(autouse=True)
def fresh_store():
    db.reset_demo_store()
    yield
    db.reset_demo_store()


def test_follow_toggles_and_you_cannot_follow_yourself():
    assert services.toggle_follow("1", "3") is True
    assert queries.is_following("1", "3") and not queries.is_following("3", "1")
    assert services.toggle_follow("1", "3") is False
    assert not queries.is_following("1", "3")
    with pytest.raises(services.ServiceError):
        services.toggle_follow("1", "1")


def test_direct_conversation_is_reused_from_either_side():
    first = services.open_direct_conversation("1", "5", now=NOW)
    assert not first["match_id"]
    assert services.open_direct_conversation("5", "1", now=NOW)["id"] == first["id"]
    assert len([c for c in db.get(CONVERSATIONS) if not c["match_id"]]) == 1
    with pytest.raises(services.ServiceError):
        services.open_direct_conversation("1", "1")


def test_direct_conversation_shows_in_the_inbox_without_a_post():
    conversation = services.open_direct_conversation("1", "5", now=NOW)
    item = [i for i in queries.get_inbox("1") if i["conversation"]["id"] == conversation["id"]][0]
    assert item["post"] is None


def test_stats_count_guests_on_my_own_meals_only():
    before, someone_else = queries.get_user_stats("1"), queries.get_user_stats("2")
    meal = services.create_meal_post("1", 48.1, -1.6, "Test dinner", "", NOW, 4, 0, {"1": 1.0}, now=NOW)
    assert queries.get_user_stats("1") == before  # nobody came yet
    for guest in ("2", "3"):
        db.insert(MATCHES, {"post_id": meal["id"], "requester_id": guest, "status": "accepted",
                            "requested_at": "2026-11-27 10:00:00", "responded_at": None})
    after = queries.get_user_stats("1")
    assert after["tables_hosted"] == before["tables_hosted"] + 1
    assert after["guests"] == before["guests"] + 2
    assert after["co2_kg"] > before["co2_kg"]
    assert queries.get_user_stats("2") == someone_else  # guests of mine are not theirs


def test_profile_tags_are_cleaned_up():
    user = services.update_profile("1", "bio", "", "", [], "", host_tags=" Cooks Italian ;; No pets;",
                                   study_year_programme=" 2nd year ")
    assert user["host_tags"] == "Cooks Italian;No pets"
    assert user["study_year_programme"] == "2nd year"


def _open(page, **state):
    at = AppTest.from_file(APP_PY, default_timeout=20)
    at.run()
    at.session_state["user_id"] = "1"
    at.session_state["mode"] = "seek"
    for key, value in state.items():
        at.session_state[key] = value
    at.switch_page(f"frontend/pages/{page}.py").run()
    assert not at.exception
    return at


def _keys(at):
    return {button.key for button in at.button}


@pytest.mark.parametrize("tab", ["photos", "reviews"])
def test_both_tabs_render_on_both_profiles(tab):
    _open("profile", profile_tab=tab)
    _open("public_profile", viewed_user_id="2", profile_tab=tab)


def test_only_other_profiles_have_follow_and_message():
    assert not {"follow_btn", "message_btn"} & _keys(_open("profile"))
    assert {"follow_btn", "message_btn"} <= _keys(_open("public_profile", viewed_user_id="3"))


def test_message_button_opens_a_direct_chat():
    at = _open("public_profile", viewed_user_id="5")
    [b for b in at.button if b.key == "message_btn"][0].click().run()
    assert not at.exception
    conversation = queries.get_conversation(at.session_state["selected_conversation_id"])
    assert not conversation["match_id"]
    assert "quick_on_my_way" in _keys(at)
