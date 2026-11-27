# -*- coding: utf-8 -*-
"""The one place a page turns "I want this" into a request: used by the Feed
card button and by the post detail page."""
import streamlit as st

from backend import demo_bot, queries, services
from backend.models import MATCH_ACCEPTED, MATCH_REQUESTED


def active_conversation(user_id, post_id):
    """The chat of this user's pending or accepted request for the post, if any."""
    for match in queries.get_matches_requested_by(user_id):
        if str(match["post_id"]) == str(post_id) and match["status"] in (MATCH_REQUESTED, MATCH_ACCEPTED):
            return queries.get_conversation_for_match(match["id"])
    return None


def start_request(post_id, user_id, now):
    """Send the request and land in the chat (or show why it can't be sent)."""
    try:
        match, conversation = services.request_item(post_id, user_id, now=now)
    except services.ServiceError as error:
        st.error(str(error))
        return
    # The owner is always an NPC here (you can't request your own post), so
    # the demo bot plays their side -- see backend/demo_bot.py.
    demo_bot.schedule_reply(match["id"], conversation["id"], now=now)
    st.session_state["selected_conversation_id"] = conversation["id"]
    st.switch_page("frontend/pages/conversation.py")
