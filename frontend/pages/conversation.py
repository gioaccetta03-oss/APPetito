# -*- coding: utf-8 -*-
"""One conversation: the request banner (if still pending) and the chat.

Opening a chat IS contacting the person -- there is no separate e-mail or
contact display anywhere in the app.
"""
from datetime import datetime

import streamlit as st

from backend import demo_bot, queries, services
from frontend import session, style

session.require_login()
user = session.get_current_user()

conversation_id = st.session_state.get("selected_conversation_id")
if not conversation_id:
    st.info("Pick a conversation from Messages first.")
    st.page_link("frontend/pages/messages.py", label="💬 Go to Messages")
    st.stop()

conversation = queries.get_conversation(conversation_id)
if conversation is None:
    st.error("This conversation no longer exists.")
    st.stop()

if str(user["id"]) not in (str(conversation["seeker_id"]), str(conversation["owner_id"])):
    st.error("You don't have access to this conversation.")
    st.stop()

services.mark_conversation_read(conversation_id, user["id"])

is_owner = str(user["id"]) == str(conversation["owner_id"])
other_user_id = conversation["owner_id"] if not is_owner else conversation["seeker_id"]
other_user = queries.get_user(other_user_id)
other_rating = queries.get_user_rating(other_user_id)

match = queries.get_match(conversation["match_id"])
post = queries.get_post_detail(match["post_id"])

st.page_link("frontend/pages/messages.py", label="💬 Back to Messages")
st.title(f"{style.KIND_EMOJI[post['kind']]} {post['title']}")
st.caption(f"with {other_user['name']}" + (f" · ⭐ {other_rating}" if other_rating else " · New user"))


@st.fragment(run_every="3s")
def render_chat():
    demo_bot.fire_due()

    # re-fetch everything fresh on every tick -- state may have changed
    match = queries.get_match(conversation["match_id"])
    post = queries.get_post_detail(match["post_id"])
    now = datetime.now()

    if match["status"] == "requested":
        if is_owner:
            deadline = services.request_deadline(match, post)
            past_deadline = now > deadline
            with st.container(border=True):
                st.write(f"**{other_user['name']}** wants **{post['title']}**")
                st.caption(
                    f"Answer by {deadline.strftime('%a %d %b, %H:%M')}"
                    + (" -- deadline passed" if past_deadline else "")
                )
                col_accept, col_decline = st.columns(2)
                if col_accept.button("Accept", type="primary", disabled=past_deadline, key="accept_btn"):
                    try:
                        services.accept_request(match["id"], now=now)
                        st.rerun(scope="fragment")
                    except services.ServiceError as error:
                        st.error(str(error))
                if col_decline.button("Decline", key="decline_btn"):
                    services.decline_request(match["id"], now=now)
                    st.rerun(scope="fragment")
        else:
            st.info("Pending -- waiting for the host to answer.")
    elif match["status"] == "accepted":
        st.success("Accepted! Remember to meet in a common area on campus \U0001f642")
        if st.button("Mark as done", key="mark_done_btn"):
            services.mark_done(match["id"], now=now)
            st.rerun(scope="fragment")
    elif match["status"] == "done":
        st.success("Done! \U0001f389 Leave a review from your Profile if you haven't yet.")
    elif match["status"] == "rejected":
        st.warning("This request was declined.")

    st.divider()

    for message in queries.get_messages(conversation["id"]):
        sender_id = message.get("sender_id")
        if not sender_id:
            st.chat_message("ai", avatar="ℹ️").write(message["text"])
        else:
            role = "user" if str(sender_id) == str(user["id"]) else "assistant"
            st.chat_message(role).write(message["text"])

    new_text = st.chat_input("Message...")
    if new_text:
        services.send_message(conversation["id"], user["id"], new_text, now=now)
        st.rerun(scope="fragment")


render_chat()
