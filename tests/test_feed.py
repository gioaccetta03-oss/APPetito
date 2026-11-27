# -*- coding: utf-8 -*-
"""Feed features: review prompt, Moments, likes, and the card button."""
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from backend import db, queries, services
from backend.models import MATCHES, REVIEW_LIKES

APP_PY = str(Path(__file__).resolve().parent.parent / "app.py")
NOW = datetime(2026, 11, 27, 12, 0)


@pytest.fixture(autouse=True)
def fresh_store():
    db.reset_demo_store()
    yield
    db.reset_demo_store()


def _done_match(requester_id="1", post_id="2"):
    return db.insert(MATCHES, {
        "post_id": post_id, "requester_id": requester_id, "status": "done",
        "requested_at": "2026-11-26 10:00:00", "responded_at": "2026-11-26 11:00:00",
    })


def test_a_done_match_waits_for_a_review_until_reviewed():
    match = _done_match()
    assert match["id"] in [item["match"]["id"] for item in queries.get_pending_reviews("1", now=NOW)]
    services.leave_review(match["id"], "1", "2", 5, "Lovely", now=NOW, photo_urls=["a.png", "b.png"])
    assert match["id"] not in [item["match"]["id"] for item in queries.get_pending_reviews("1", now=NOW)]


def test_only_one_review_per_match():
    match = _done_match()
    services.leave_review(match["id"], "1", "2", 5, "Lovely", now=NOW)
    with pytest.raises(services.ServiceError):
        services.leave_review(match["id"], "1", "2", 4, "Again", now=NOW)


def test_accepted_meal_is_reviewable_only_after_it_happened():
    match = db.insert(MATCHES, {
        "post_id": "13", "requester_id": "5", "status": "accepted",
        "requested_at": "2026-11-26 10:00:00", "responded_at": "2026-11-26 11:00:00",
    })
    event_at = queries.get_post_detail("13")["event_at"]
    before = queries.get_pending_reviews("5", now=event_at - timedelta(hours=1))
    after = queries.get_pending_reviews("5", now=event_at + timedelta(hours=1))
    assert match["id"] not in [item["match"]["id"] for item in before]
    assert match["id"] in [item["match"]["id"] for item in after]


def test_moments_are_newest_first_and_carry_photos():
    match = _done_match()
    review = services.leave_review(match["id"], "1", "2", 5, "Lovely",
                                   now=NOW + timedelta(days=30), photo_urls=["a.png", "b.png"])
    first = queries.get_moments("1")[0]
    assert first["review"]["id"] == review["id"]
    assert first["photos"] == ["a.png", "b.png"]


def test_like_toggles_and_is_counted_once_per_user():
    review_id = queries.get_moments("1")[0]["review"]["id"]
    assert services.toggle_like("1", review_id) is True
    moment = [m for m in queries.get_moments("1") if m["review"]["id"] == review_id][0]
    assert (moment["like_count"], moment["liked"]) == (1, True)
    assert services.toggle_like("1", review_id) is False
    assert db.get(REVIEW_LIKES, {"review_id": review_id}) == []


def test_delete_refuses_an_empty_filter():
    with pytest.raises(ValueError):
        db.delete(REVIEW_LIKES, {})


def test_meal_type_uses_the_stored_value_else_the_hour():
    assert queries.meal_type({"event_at": NOW.replace(hour=13)}) == "lunch"
    assert queries.meal_type({"event_at": NOW.replace(hour=20)}) == "dinner"
    assert queries.meal_type({"event_at": NOW.replace(hour=20), "meal_type": "lunch"}) == "lunch"


def _feed(category=None):
    at = AppTest.from_file(APP_PY, default_timeout=20)
    at.run()
    at.session_state["user_id"] = "1"
    at.session_state["mode"] = "seek"
    if category:
        at.session_state["feed_category"] = category
    at.switch_page("frontend/pages/feed.py").run()
    assert not at.exception
    return at


@pytest.mark.parametrize("category", ["for_you", "food", "meal", "moments"])
def test_every_category_renders(category):
    _feed(category)


def test_review_prompt_appears_for_a_finished_match():
    _done_match()
    at = _feed()
    assert at.feedback


def test_card_button_sends_a_request_and_opens_the_chat():
    at = _feed("food")
    before = len(db.get(MATCHES, {"requester_id": "1"}))
    buttons = [b for b in at.button if b.key and b.key.startswith("request_")]
    assert buttons
    buttons[0].click().run()
    assert not at.exception
    assert len(db.get(MATCHES, {"requester_id": "1"})) == before + 1
    assert at.session_state["selected_conversation_id"]
