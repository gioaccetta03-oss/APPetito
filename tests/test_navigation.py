# -*- coding: utf-8 -*-
"""The back arrow on Profile and Settings: always there, goes back."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP_PY = str(Path(__file__).resolve().parent.parent / "app.py")


def _app(mode="seek"):
    at = AppTest.from_file(APP_PY, default_timeout=20)
    at.run()
    at.session_state["user_id"] = "1"
    if mode:
        at.session_state["mode"] = mode
    return at


def _go(at, page):
    at.switch_page(f"frontend/pages/{page}.py").run()
    assert not at.exception


def _back(at):
    at.button(key="header_back_btn").click().run()
    assert not at.exception
    # the test runner keeps rerunning the page it last switched to itself, so
    # point it at the screen the app has just moved to
    _go(at, at.session_state["nav_current"][0])


def _screen(at):
    return at.session_state["nav_current"][0]


@pytest.mark.parametrize("page, state", [
    ("profile", {}), ("settings", {}), ("public_profile", {"viewed_user_id": "3"}),
])
def test_arrow_is_always_there(page, state):
    for mode in ("seek", "offer", None):
        at = _app(mode)
        for key, value in state.items():
            at.session_state[key] = value
        _go(at, page)
        assert "header_back_btn" in {button.key for button in at.button}


def test_arrow_returns_to_the_previous_screen_step_by_step():
    at = _app()
    for page in ("messages", "profile", "settings"):
        _go(at, page)
    _back(at)
    assert _screen(at) == "profile"
    _back(at)
    assert _screen(at) == "messages"


def test_avatar_then_back():
    at = _app()
    _go(at, "map")
    at.button(key="header_avatar_btn").click().run()
    assert _screen(at) == "profile"
    _back(at)
    assert _screen(at) == "map"


def test_back_between_two_students_profiles_restores_the_first_one():
    at = _app()
    _go(at, "messages")
    at.session_state["viewed_user_id"] = "3"
    _go(at, "public_profile")
    at.session_state["viewed_user_id"] = "5"
    at.run()
    _back(at)
    assert at.session_state["viewed_user_id"] == "3"
    _back(at)
    assert _screen(at) == "messages"


@pytest.mark.parametrize("mode, expected", [("seek", "feed"), ("offer", "offer"), (None, "welcome")])
def test_without_history_the_mode_decides(mode, expected):
    at = _app(mode)
    _go(at, "settings")
    at.session_state["nav_stack"] = []
    _back(at)
    assert _screen(at) == expected
