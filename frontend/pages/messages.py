# -*- coding: utf-8 -*-
"""Messages: every conversation you're part of, most recently active first."""
import streamlit as st

from backend import queries
from frontend import session

session.require_login()
user = session.get_current_user()

st.title("\U0001f4ac Messages")

conversations = queries.get_conversations_for_user(user["id"])
if not conversations:
    st.info("No conversations yet. Request a food item or a seat at a meal to start one!")

STATUS_BADGE = {
    "requested": "\U0001f7e1 Pending",
    "accepted": "\U0001f7e2 Accepted",
    "done": "✅ Done",
    "rejected": "\U0001f534 Declined",
}

for conversation in conversations:
    match = queries.get_match(conversation["match_id"])
    if match is None:
        continue
    post = queries.get_post(match["post_id"])
    if post is None:
        continue

    is_owner = str(user["id"]) == str(conversation["owner_id"])
    other_user_id = conversation["owner_id"] if not is_owner else conversation["seeker_id"]
    other_user = queries.get_user(other_user_id)
    other_rating = queries.get_user_rating(other_user_id)
    unread = queries.get_unread_count(conversation["id"], user["id"])

    messages = queries.get_messages(conversation["id"])
    last_message = messages[-1]["text"] if messages else ""
    if len(last_message) > 80:
        last_message = last_message[:80] + "..."

    with st.container(border=True):
        col_info, col_action = st.columns([5, 2])
        with col_info:
            name = other_user["name"] if other_user else "Unknown"
            rating_text = f" ⭐ {other_rating}" if other_rating else " (new user)"
            unread_text = f" \U0001f535 {unread} new" if unread else ""
            st.markdown(f"**{name}**{rating_text}{unread_text}")
            st.caption(post["title"])
            st.caption(last_message)
        with col_action:
            st.caption(STATUS_BADGE.get(match["status"], match["status"]))
            if st.button("Open", key=f"open_{conversation['id']}", use_container_width=True):
                st.session_state["selected_conversation_id"] = conversation["id"]
                st.switch_page("frontend/pages/conversation.py")
