# -*- coding: utf-8 -*-
"""Simulated payment: who can pay, when, and what the chat shows."""
from datetime import datetime
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from backend import db, queries, services
from backend.models import MEALS

APP_PY = str(Path(__file__).resolve().parent.parent / "app.py")
NOW = datetime(2026, 11, 27, 12, 0)


def _paid_request(price=3.0, accept=True):
    """User 1 asks for a seat at user 2's new meal."""
    meal = services.create_meal_post("2", 48.11, -1.68, "Paid dinner", "", datetime(2027, 1, 10, 20, 0),
                                     3, price, {}, now=NOW)
    match, conversation = services.request_item(meal["id"], "1", now=NOW)
    if accept:
        services.accept_request(match["id"], now=NOW)
    return match["id"], conversation["id"]


def test_choose_then_pay_records_everything_and_tells_the_chat():
    match_id, conversation_id = _paid_request()
    services.choose_payment_method(match_id, "1", "transfer")
    assert queries.get_match(match_id)["payment_method"] == "transfer"
    assert not queries.is_paid(queries.get_match(match_id))

    services.mark_paid(match_id, "1", now=NOW)
    match = queries.get_match(match_id)
    assert queries.is_paid(match) and match["paid_at"] == "2026-11-27 12:00:00"
    last = queries.get_messages(conversation_id)[-1]
    payer = queries.get_user("1")["name"].split()[0]
    assert not last["sender_id"]  # a system message
    assert last["text"] == f"{payer} paid €3.00 by bank transfer"


@pytest.mark.parametrize("status_change", [None, "decline"])
def test_no_payment_while_pending_or_declined(status_change):
    match_id, _ = _paid_request(accept=False)
    if status_change:
        services.decline_request(match_id, now=NOW)
    with pytest.raises(services.ServiceError):
        services.choose_payment_method(match_id, "1", "transfer")


def test_payment_rules():
    match_id, _ = _paid_request()
    with pytest.raises(services.ServiceError):   # the owner can't pay for the guest
        services.choose_payment_method(match_id, "2", "transfer")
    with pytest.raises(services.ServiceError):   # unknown method
        services.choose_payment_method(match_id, "1", "cheque")
    with pytest.raises(services.ServiceError):   # no method chosen yet
        services.mark_paid(match_id, "1", now=NOW)
    services.choose_payment_method(match_id, "1", "transfer")
    services.mark_paid(match_id, "1", now=NOW)
    with pytest.raises(services.ServiceError):   # only once
        services.mark_paid(match_id, "1", now=NOW)
    with pytest.raises(services.ServiceError):   # the method is frozen after paying
        services.choose_payment_method(match_id, "1", "transfer")


def test_free_offer_has_nothing_to_pay():
    match_id, _ = _paid_request(price=0)
    with pytest.raises(services.ServiceError):
        services.choose_payment_method(match_id, "1", "transfer")


def _chat(conversation_id, user_id="1"):
    at = AppTest.from_file(APP_PY, default_timeout=20)
    at.run()
    at.session_state["user_id"] = user_id
    at.session_state["mode"] = "seek"
    at.session_state["selected_conversation_id"] = conversation_id
    at.switch_page("frontend/pages/conversation.py").run()
    assert not at.exception
    return at


def _text(at):
    return " ".join(block.value for block in at.markdown)


def test_card_is_hidden_until_accepted():
    _match_id, conversation_id = _paid_request(accept=False)
    at = _chat(conversation_id)
    assert not at.radio and "apt-pay-title" not in _text(at)


def test_seeker_pays_in_the_chat_and_both_sides_see_it():
    match_id, conversation_id = _paid_request()
    seeker = _chat(conversation_id)
    assert "€3.00 per seat" in _text(seeker)
    assert seeker.button(key="pay_btn").disabled
    assert "Waiting for" in _text(_chat(conversation_id, "2"))   # owner, nothing chosen

    seeker.radio(key=f"pay_method_{match_id}").set_value("card_demo").run()
    assert "will pay: Card (in-app, demo)" in _text(_chat(conversation_id, "2"))
    seeker.button(key="pay_btn").click().run()
    assert not seeker.exception
    assert queries.is_paid(queries.get_match(match_id))
    for viewer in ("1", "2"):
        assert "Paid ✓ · Card (in-app, demo)" in _text(_chat(conversation_id, viewer))


def test_free_offer_shows_one_line_and_no_controls():
    _match_id, conversation_id = _paid_request(price=0)
    at = _chat(conversation_id)
    assert "Free: no payment needed" in _text(at)
    assert not at.radio and "pay_btn" not in {button.key for button in at.button}
