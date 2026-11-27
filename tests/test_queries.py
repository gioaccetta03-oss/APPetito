# -*- coding: utf-8 -*-
from backend import queries


def test_get_feed_excludes_own_posts():
    feed = queries.get_feed(status="open", exclude_user_id="1")
    assert all(post["user_id"] != "1" for post in feed)


def test_get_feed_without_exclude_includes_everyone():
    feed = queries.get_feed(status="open")
    assert any(post["user_id"] == "1" for post in feed)


def test_get_conversations_for_user_includes_both_sides():
    # seed: conversation 1 has Luca (1) as owner, conversation 3 has Luca as seeker
    conversations = queries.get_conversations_for_user("1")
    ids = {c["id"] for c in conversations}
    assert "1" in ids
    assert "3" in ids


def test_get_messages_sorted_oldest_first():
    messages = queries.get_messages("3")
    sent_times = [queries.parse_ts(m["sent_at"]) for m in messages]
    assert sent_times == sorted(sent_times)


def test_get_unread_count_ignores_own_messages():
    # seed: conversation 1's only message was sent by the requester (9), unread
    assert queries.get_unread_count("1", viewer_id="1") == 1  # Luca (owner) hasn't read it
    assert queries.get_unread_count("1", viewer_id="9") == 0  # the sender has nothing unread
