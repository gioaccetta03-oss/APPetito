# -*- coding: utf-8 -*-
from backend import queries


def test_get_feed_excludes_own_posts():
    feed = queries.get_feed(status="open", exclude_user_id="1")
    assert all(post["user_id"] != "1" for post in feed)


def test_get_feed_without_exclude_includes_everyone():
    feed = queries.get_feed(status="open")
    assert any(post["user_id"] == "1" for post in feed)
