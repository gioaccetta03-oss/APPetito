# -*- coding: utf-8 -*-
"""Smoke tests: every page must run without raising, in demo (CSV) mode.

These are rooted at app.py (the real multipage entry point) rather than at
individual page files, because st.switch_page only resolves pages that were
registered through st.navigation -- exactly what app.py does.
"""
from pathlib import Path

from streamlit.testing.v1 import AppTest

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
    at.button[0].click().run()  # "Log in" -> Welcome
    assert not at.exception
    assert at.session_state["user_id"] == "1"

    [button for button in at.button if button.label == "Seek"][0].click().run()
    assert not at.exception
    assert at.session_state["mode"] == "active"


def test_login_then_welcome_then_offer_reaches_offer_form():
    at = _app()
    at.run()
    at.button[0].click().run()  # "Log in" -> Welcome
    [button for button in at.button if button.label == "Offer"][0].click().run()
    assert not at.exception


def _logged_in_app():
    at = _app()
    at.run()
    at.session_state["user_id"] = "1"
    at.session_state["mode"] = "active"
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


def test_post_detail_page_runs_with_a_selected_post():
    at = _logged_in_app()
    at.session_state["selected_post_id"] = "2"  # owned by another user
    at.switch_page("frontend/pages/post_detail.py").run()
    assert not at.exception


def test_post_detail_page_without_a_selected_post_stops_cleanly():
    at = _logged_in_app()
    at.switch_page("frontend/pages/post_detail.py").run()
    assert not at.exception


def test_bottom_nav_shows_only_messages_and_profile_before_seek_or_offer():
    at = _app()
    at.run()
    at.button[0].click().run()  # "Log in" -> Welcome, mode not chosen yet
    labels = {link.label for link in at.get("page_link")}
    assert labels == {"💬 Messages", "👤 Profile"}


def test_bottom_nav_shows_all_four_once_active():
    at = _logged_in_app()
    at.switch_page("frontend/pages/profile.py").run()  # no extra page_link of its own
    labels = {link.label for link in at.get("page_link")}
    assert labels == {"📋 Feed", "🗺️ Map", "💬 Messages", "👤 Profile"}
