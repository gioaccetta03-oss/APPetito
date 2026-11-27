# -*- coding: utf-8 -*-
"""Smoke tests: every page must run without raising, in demo (CSV) mode."""
from pathlib import Path

from streamlit.testing.v1 import AppTest

PAGES_DIR = Path(__file__).resolve().parent.parent / "frontend" / "pages"
TIMEOUT = 15  # generous: the first pandas import in a test run can be slow


def _page(name):
    return AppTest.from_file(str(PAGES_DIR / name), default_timeout=TIMEOUT)


def _run_home():
    at = _page("home.py")
    at.run()
    assert not at.exception
    return at


def test_home_page_runs():
    _run_home()


def test_explore_page_runs_after_login():
    at = _run_home()
    at.selectbox[0].select_index(0).run()  # pick the first demo user
    explore = _page("explore.py")
    explore.session_state["user_id"] = at.session_state["user_id"]
    explore.run()
    assert not explore.exception


def test_offer_page_runs_after_login():
    at = _run_home()
    at.selectbox[0].select_index(0).run()
    offer = _page("offer.py")
    offer.session_state["user_id"] = at.session_state["user_id"]
    offer.run()
    assert not offer.exception


def test_profile_page_runs_after_login():
    at = _run_home()
    at.selectbox[0].select_index(0).run()
    profile = _page("profile.py")
    profile.session_state["user_id"] = at.session_state["user_id"]
    profile.run()
    assert not profile.exception


def test_post_detail_page_runs_with_a_selected_post():
    at = _run_home()
    at.selectbox[0].select_index(0).run()
    detail = _page("post_detail.py")
    detail.session_state["user_id"] = at.session_state["user_id"]
    detail.session_state["selected_post_id"] = "1"
    detail.run()
    assert not detail.exception


def test_post_detail_page_without_a_selected_post_stops_cleanly():
    at = _run_home()
    at.selectbox[0].select_index(0).run()
    detail = _page("post_detail.py")
    detail.session_state["user_id"] = at.session_state["user_id"]
    detail.run()
    assert not detail.exception
