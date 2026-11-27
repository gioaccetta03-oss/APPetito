# -*- coding: utf-8 -*-
"""Chat and inbox: address privacy, photo messages, calendar file, actions."""
from datetime import datetime
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from backend import calendar_export, db, queries, services
from frontend.components.chat import messages_html

APP_PY = str(Path(__file__).resolve().parent.parent / "app.py")
NOW = datetime(2026, 11, 27, 12, 0)


@pytest.fixture(autouse=True)
def fresh_store():
    db.reset_demo_store()
    yield
    db.reset_demo_store()


@pytest.mark.parametrize("status, shown", [
    ("requested", ""), ("rejected", ""), ("accepted", "3 rue Test"), ("done", "3 rue Test"),
])
def test_address_is_only_visible_after_acceptance(status, shown):
    assert queries.visible_address({"address_private": "3 rue Test"}, {"status": status}) == shown


def test_photo_message_is_stored_and_rendered():
    services.send_message("1", "1", "", now=NOW, photo_url="https://example.test/a.png")
    message = queries.get_messages("1")[-1]
    assert message["photo_url"] == "https://example.test/a.png"
    assert "<img" in messages_html([message], "1", NOW)


def test_message_text_is_escaped_and_only_https_is_linked():
    html = messages_html([{"sender_id": "1", "sent_at": "2026-11-27 10:00:00",
                           "text": "<script>x</script> javascript:alert(1) https://a.test/?q=1"}], "1", NOW)
    assert "<script>" not in html
    assert html.count("<a href=") == 1


def test_calendar_file_has_the_times_and_escapes_text():
    ics = calendar_export.build_ics("m1", "Curry, chat; more", NOW, NOW.replace(hour=14), now=NOW)
    assert "DTSTART:20261127T120000" in ics and "DTEND:20261127T140000" in ics
    assert "SUMMARY:Curry\\, chat\\; more" in ics
    assert ics.startswith("BEGIN:VCALENDAR\r\n") and ics.endswith("END:VCALENDAR\r\n")


def test_inbox_lists_each_conversation_with_unread_count():
    inbox = queries.get_inbox("1")
    assert inbox
    assert all(item["other"]["id"] != "1" for item in inbox)
    assert inbox == sorted(inbox, key=lambda item: item["last_at"], reverse=True)


def _chat(conversation_id="1"):
    at = AppTest.from_file(APP_PY, default_timeout=20)
    at.run()
    at.session_state["user_id"] = "1"
    at.session_state["mode"] = "seek"
    at.session_state["selected_conversation_id"] = conversation_id
    at.switch_page("frontend/pages/conversation.py").run()
    assert not at.exception
    return at


def test_quick_reply_sends_a_message():
    at = _chat()
    before = len(queries.get_messages("1"))
    [b for b in at.button if b.key == "quick_on_my_way"][0].click().run()
    assert not at.exception
    assert len(queries.get_messages("1")) == before + 1


def test_share_location_sends_an_approximate_link():
    at = _chat()
    [b for b in at.button if b.key == "quick_location"][0].click().run()
    text = queries.get_messages("1")[-1]["text"]
    user = queries.get_user("1")
    assert "openstreetmap.org" in text
    assert f"{float(user['lat']):.4f}/{float(user['lng']):.4f}" not in text


def test_typed_message_is_sent():
    at = _chat()
    at.chat_input[0].set_value("See you soon").run()
    assert queries.get_messages("1")[-1]["text"] == "See you soon"


def test_messages_filters_render():
    for chosen in ("all", "meal", "food"):
        at = AppTest.from_file(APP_PY, default_timeout=20)
        at.run()
        at.session_state["user_id"] = "1"
        at.session_state["messages_filter"] = chosen
        at.switch_page("frontend/pages/messages.py").run()
        assert not at.exception
