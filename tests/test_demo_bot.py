# -*- coding: utf-8 -*-
"""The demo bot plays the NPC owner's side when the demo account is the
seeker. Tested through AppTest since it lives in st.session_state."""
import time
from pathlib import Path

from streamlit.testing.v1 import AppTest

from backend import queries

APP_PY = str(Path(__file__).resolve().parent.parent / "app.py")


def _request_post_3_as_demo_user():
    """Logs in, requests post 3 ("Unopened bag of rice", owned by NPC user 3),
    and returns the AppTest instance sitting on the resulting conversation."""
    at = AppTest.from_file(APP_PY, default_timeout=15)
    at.run()
    at.session_state["user_id"] = "1"
    at.session_state["mode"] = "seek"
    at.session_state["selected_post_id"] = "3"
    at.switch_page("frontend/pages/post_detail.py").run()
    [button for button in at.button if button.key == "detail_cta_btn"][0].click().run()
    return at


def test_demo_bot_schedules_a_reply_on_request():
    at = _request_post_3_as_demo_user()
    assert not at.exception
    due = at.session_state.get("demo_bot_due", {})
    assert len(due) == 1


def test_demo_bot_auto_replies_and_accepts_after_the_delay():
    at = _request_post_3_as_demo_user()

    time.sleep(5)  # the bot's reply is scheduled ~4s out
    at.switch_page("frontend/pages/conversation.py").run()

    assert not at.exception
    assert at.session_state.get("demo_bot_due") == {}
    conversation_id = at.session_state["selected_conversation_id"]
    texts = [message["text"] for message in queries.get_messages(conversation_id)]
    assert any("sounds good" in text.lower() or "happy to share" in text.lower()
               or "works for me" in text.lower() for text in texts)
    match_id = queries.get_conversation(conversation_id)["match_id"]
    assert queries.get_match(match_id)["status"] == "accepted"


def test_demo_bot_disabled_does_not_auto_accept():
    at = _request_post_3_as_demo_user()
    at.session_state["demo_bot_enabled"] = False

    time.sleep(5)
    at.switch_page("frontend/pages/conversation.py").run()

    assert not at.exception
    conversation_id = at.session_state["selected_conversation_id"]
    match_id = queries.get_conversation(conversation_id)["match_id"]
    assert queries.get_match(match_id)["status"] == "requested"
    assert any(info.value.startswith("Waiting for") for info in at.info)
