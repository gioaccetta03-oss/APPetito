# -*- coding: utf-8 -*-
"""Service-layer tests for the request -> chat flow, running against the
demo CSV data (no Supabase needed)."""
from datetime import datetime

import pytest

from backend import queries, services
from backend.models import (
    MATCH_ACCEPTED, MATCH_DONE, MATCH_REJECTED, MATCH_REQUESTED,
    STATUS_MATCHED, STATUS_OPEN,
)


def test_request_item_creates_requested_match_and_conversation():
    match, conversation = services.request_item("3", seeker_id="5")  # "Unopened bag of rice", owned by 3
    assert match["status"] == MATCH_REQUESTED
    assert conversation["seeker_id"] == "5"
    assert conversation["owner_id"] == "3"
    messages = queries.get_messages(conversation["id"])
    assert len(messages) == 1
    assert messages[0]["sender_id"] == "5"


def test_request_item_rejects_own_post():
    with pytest.raises(services.ServiceError):
        services.request_item("3", seeker_id="3")


def test_request_item_rejects_unavailable_post():
    with pytest.raises(services.ServiceError):
        services.request_item("2", seeker_id="5")  # already "closed"


def test_request_item_rejects_duplicate_request():
    services.request_item("3", seeker_id="5")
    with pytest.raises(services.ServiceError):
        services.request_item("3", seeker_id="5")


def test_accept_food_request_closes_post_and_sends_system_message():
    match, conversation = services.request_item("3", seeker_id="5", now=datetime(2026, 11, 27, 9, 0, 0))
    services.accept_request(match["id"], now=datetime(2026, 11, 27, 9, 5, 0))

    assert queries.get_post("3")["status"] == STATUS_MATCHED
    messages = queries.get_messages(conversation["id"])
    assert any(not message["sender_id"] for message in messages)  # the system "accepted" message


def test_accept_food_request_fails_after_expiry():
    match, _ = services.request_item("3", seeker_id="5", now=datetime(2026, 11, 20, 9, 0, 0))
    with pytest.raises(services.ServiceError):  # post 3 expires 2027-06-01
        services.accept_request(match["id"], now=datetime(2027, 7, 1, 0, 0, 0))


def test_request_seat_then_accept_decrements_seats():
    post_id = "18"  # "Gluten-free dinner party", seats_total 2, seats_left 2, event 2026-11-30 20:00
    match, _ = services.request_item(post_id, seeker_id="1", now=datetime(2026, 11, 27, 10, 0, 0))
    services.accept_request(match["id"], now=datetime(2026, 11, 27, 11, 0, 0))

    meal = queries.get_post_detail(post_id)["meal"]
    assert int(meal["seats_left"]) == 1
    assert queries.get_post(post_id)["status"] == STATUS_OPEN


def test_accept_meal_request_fails_after_deadline():
    post_id = "15"  # "Vegetarian potluck", event 2026-11-28 19:30
    match, _ = services.request_item(post_id, seeker_id="2", now=datetime(2026, 11, 27, 5, 0, 0))
    with pytest.raises(services.ServiceError):
        services.accept_request(match["id"], now=datetime(2026, 11, 28, 20, 0, 0))


def test_last_seat_closes_post_and_auto_declines_remaining_requests():
    post_id = "18"  # "Gluten-free dinner party", seats_total 2, owner is user 5
    match_a, _ = services.request_item(post_id, seeker_id="1", now=datetime(2026, 11, 27, 9, 0, 0))
    match_b, _ = services.request_item(post_id, seeker_id="2", now=datetime(2026, 11, 27, 9, 0, 0))
    match_c, conversation_c = services.request_item(post_id, seeker_id="3", now=datetime(2026, 11, 27, 9, 0, 0))

    services.accept_request(match_a["id"], now=datetime(2026, 11, 27, 10, 0, 0))
    assert queries.get_post(post_id)["status"] == STATUS_OPEN  # one seat left

    services.accept_request(match_b["id"], now=datetime(2026, 11, 27, 10, 5, 0))

    assert queries.get_post(post_id)["status"] == STATUS_MATCHED
    assert queries.get_match(match_c["id"])["status"] == MATCH_REJECTED
    messages_c = queries.get_messages(conversation_c["id"])
    assert any(not message["sender_id"] for message in messages_c)  # auto-decline system message


def test_decline_request_sends_system_message():
    match, conversation = services.request_item("3", seeker_id="5")
    services.decline_request(match["id"])
    assert queries.get_match(match["id"])["status"] == MATCH_REJECTED
    messages = queries.get_messages(conversation["id"])
    assert any("declined" in message["text"].lower() for message in messages)


def test_mark_done_requires_accepted_status():
    match, _ = services.request_item("3", seeker_id="5")
    with pytest.raises(services.ServiceError):
        services.mark_done(match["id"])

    services.accept_request(match["id"])
    done = services.mark_done(match["id"])
    assert done["status"] == MATCH_DONE


def test_mark_conversation_read_marks_other_senders_messages():
    match, conversation = services.request_item("3", seeker_id="5")
    services.send_message(conversation["id"], None, "a system note")
    services.mark_conversation_read(conversation["id"], viewer_id="3")  # the owner reading

    for message in queries.get_messages(conversation["id"]):
        assert message["read_at"]  # seeker's message + the system note are both now read


def test_send_message_bumps_conversation_last_message_at():
    match, conversation = services.request_item("3", seeker_id="5", now=datetime(2026, 11, 27, 9, 0, 0))
    services.send_message(conversation["id"], "3", "sounds good", now=datetime(2026, 11, 27, 9, 30, 0))

    updated = queries.get_conversation(conversation["id"])
    assert updated["last_message_at"] == "2026-11-27 09:30:00"
