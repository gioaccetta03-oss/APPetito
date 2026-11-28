# -*- coding: utf-8 -*-
"""Smoke tests: every page must run without raising, in demo (CSV) mode.

These are rooted at app.py (the real multipage entry point) rather than at
individual page files, because st.switch_page only resolves pages that were
registered through st.navigation -- exactly what app.py does.
"""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from backend import queries

APP_PY = str(Path(__file__).resolve().parent.parent / "app.py")
TIMEOUT = 15  # generous: the first pandas import in a test run can be slow


def _app():
    return AppTest.from_file(APP_PY, default_timeout=TIMEOUT)


def test_login_page_runs():
    at = _app()
    at.run()
    assert not at.exception


def test_login_then_welcome_then_seek_reaches_feed():
    at = _app()
    at.run()
    at.button(key="login_btn").click().run()  # "Log in" -> Welcome
    assert not at.exception
    assert at.session_state["user_id"] == "1"

    [button for button in at.button if button.key == "btn_title_seek"][0].click().run()
    assert not at.exception
    assert at.session_state["mode"] == "seek"


def test_login_then_welcome_then_offer_reaches_offer_form():
    at = _app()
    at.run()
    at.button(key="login_btn").click().run()  # "Log in" -> Welcome
    [button for button in at.button if button.key == "btn_title_offer"][0].click().run()
    assert not at.exception


def _logged_in_app():
    at = _app()
    at.run()
    at.session_state["user_id"] = "1"
    at.session_state["mode"] = "seek"
    return at


def test_feed_page_runs():
    at = _logged_in_app()
    at.switch_page("frontend/pages/feed.py").run()
    assert not at.exception


def test_map_page_runs():
    at = _logged_in_app()
    at.switch_page("frontend/pages/map.py").run()
    assert not at.exception


def test_messages_page_runs():
    at = _logged_in_app()
    at.switch_page("frontend/pages/messages.py").run()
    assert not at.exception


def test_conversation_page_runs_as_owner_with_pending_request():
    at = _logged_in_app()
    at.session_state["selected_conversation_id"] = "1"  # seed: Hana requesting Luca's yogurts
    at.switch_page("frontend/pages/conversation.py").run()
    assert not at.exception


def test_conversation_page_without_a_selected_conversation_stops_cleanly():
    at = _logged_in_app()
    at.switch_page("frontend/pages/conversation.py").run()
    assert not at.exception


def test_profile_page_runs():
    at = _logged_in_app()
    at.switch_page("frontend/pages/profile.py").run()
    assert not at.exception


def test_settings_page_runs():
    at = _logged_in_app()
    at.switch_page("frontend/pages/settings.py").run()
    assert not at.exception


def test_profile_gear_icon_opens_settings():
    at = _logged_in_app()
    at.switch_page("frontend/pages/profile.py").run()
    [button for button in at.button if button.key == "header_settings_btn"][0].click().run()
    assert not at.exception
    assert any("Settings" in md.value for md in at.markdown)


def test_post_detail_page_runs_with_a_selected_post():
    at = _logged_in_app()
    at.session_state["selected_post_id"] = "2"  # owned by another user
    at.switch_page("frontend/pages/post_detail.py").run()
    assert not at.exception


def test_post_detail_page_without_a_selected_post_stops_cleanly():
    at = _logged_in_app()
    at.switch_page("frontend/pages/post_detail.py").run()
    assert not at.exception


def test_public_profile_page_runs():
    at = _logged_in_app()
    at.session_state["viewed_user_id"] = "3"  # Mei Chen, an NPC
    at.switch_page("frontend/pages/public_profile.py").run()
    assert not at.exception
    assert any("Mei Chen" in block.value for block in at.markdown)


def test_public_profile_page_without_a_selected_user_stops_cleanly():
    at = _logged_in_app()
    at.switch_page("frontend/pages/public_profile.py").run()
    assert not at.exception


def test_clicking_owner_name_on_feed_card_opens_their_public_profile():
    at = _logged_in_app()
    at.switch_page("frontend/pages/feed.py").run()
    assert not at.exception
    name_buttons = [button for button in at.button if button.key and button.key.startswith("user_link_card_")]
    assert name_buttons  # at least one post card rendered with a clickable owner name

    name_buttons[0].click().run()
    assert not at.exception
    assert at.session_state.get("viewed_user_id")


def test_bottom_nav_shows_only_messages_and_profile_before_seek_or_offer():
    at = _app()
    at.run()
    at.button(key="login_btn").click().run()  # "Log in" -> Welcome, mode not chosen yet
    labels = {link.label for link in at.get("page_link")}
    assert labels == {"Messages", "Profile"}


def test_bottom_nav_shows_all_four_once_active():
    at = _logged_in_app()
    at.switch_page("frontend/pages/profile.py").run()  # no extra page_link of its own
    labels = {link.label for link in at.get("page_link")}
    assert labels == {"Feed", "Map", "Messages", "Profile"}


@pytest.mark.parametrize("page, state", [
    ("welcome", {}),
    ("feed", {}),
    ("map", {}),
    ("messages", {}),
    ("conversation", {"selected_conversation_id": "1"}),
    ("conversation", {}),
    ("profile", {}),
    ("public_profile", {"viewed_user_id": "3"}),
    ("offer", {}),
    ("host_meal", {}),
    ("give_food", {}),
    ("post_detail", {"selected_post_id": "2"}),
    ("settings", {}),
])
def test_every_page_has_the_settings_gear(page, state):
    at = _logged_in_app()
    for key, value in state.items():
        at.session_state[key] = value
    at.switch_page(f"frontend/pages/{page}.py").run()
    assert not at.exception
    assert "header_settings_btn" in {button.key for button in at.button}


def test_header_avatar_opens_own_profile():
    at = _logged_in_app()
    at.switch_page("frontend/pages/messages.py").run()
    [button for button in at.button if button.key == "header_avatar_btn"][0].click().run()
    assert not at.exception
    assert "header_settings_btn" in {button.key for button in at.button}


def test_welcome_shows_two_tabs_even_after_a_mode_was_chosen():
    at = _logged_in_app()  # mode is already "seek"
    at.switch_page("frontend/pages/welcome.py").run()
    assert {link.label for link in at.get("page_link")} == {"Messages", "Profile"}


def test_login_page_has_the_form_and_demo_notices():
    at = _app()
    at.run()
    assert {"login_email", "login_password"} <= {box.key for box in at.text_input}
    # both come pre-filled for the demo account
    assert at.text_input(key="login_email").value == queries.get_user("1")["email"]
    assert at.text_input(key="login_password").value
    at.button(key="forgot_btn").click().run()
    assert not at.exception and at.info
    assert "user_id" not in at.session_state  # doesn't sign anybody in

    at = _app()
    at.run()
    at.button(key="signup_btn").click().run()
    assert not at.exception
    assert "user_id" not in at.session_state  # the mock identification screen doesn't sign anybody in either
    assert "signup_university" in {box.key for box in at.selectbox}
    assert "signup_email" in {box.key for box in at.text_input}


def test_whatever_is_typed_as_password_is_not_kept_after_login():
    at = _app()
    at.run()
    at.text_input(key="login_password").set_value("not-a-real-password").run()
    at.button(key="login_btn").click().run()
    assert not at.exception and at.session_state["user_id"] == "1"
    at.switch_page("frontend/pages/messages.py").run()
    assert "login_password" not in at.session_state

