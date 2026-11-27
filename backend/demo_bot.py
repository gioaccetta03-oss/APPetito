# -*- coding: utf-8 -*-
"""Simulates "the other side" of a conversation.

There is only one real account in this demo (see frontend/session.py), so
when it sends a request to an NPC-owned post, nobody would ever reply or
accept it. This module fakes that: a few seconds after the demo user sends
a request, the NPC owner auto-replies and auto-accepts (unless turned off in
Settings). It is the ONLY place that pretends to be someone else -- every
other module always acts as the real logged-in user.

The scheduling itself lives in st.session_state, not the database: it is
purely a demo convenience for a single browser session, never something
other users need to see.
"""
import random
from datetime import datetime, timedelta

import streamlit as st

from backend import queries, services

AUTO_REPLY_DELAY_SECONDS = 4

_REPLIES = [
    "Sure thing, that works for me!",
    "Of course, happy to share it with you!",
    "Sounds good, see you soon!",
]

_SESSION_KEY = "demo_bot_due"
_ENABLED_KEY = "demo_bot_enabled"


def is_enabled():
    return st.session_state.get(_ENABLED_KEY, True)


def set_enabled(value):
    st.session_state[_ENABLED_KEY] = value


def schedule_reply(match_id, conversation_id, now=None):
    """Call right after the demo user sends a request to an NPC-owned post."""
    due_at = (now or datetime.now()) + timedelta(seconds=AUTO_REPLY_DELAY_SECONDS)
    due_map = st.session_state.setdefault(_SESSION_KEY, {})
    due_map[str(match_id)] = {"conversation_id": conversation_id, "due_at": due_at}


def fire_due(now=None):
    """Call on every chat refresh tick: send any due auto-replies and auto-accept.

    Silently skipped if the demo bot is disabled, or if the request was
    already resolved some other way (e.g. the owner answered for real).
    """
    if not is_enabled():
        return
    now = now or datetime.now()
    due_map = st.session_state.get(_SESSION_KEY, {})
    for match_id, info in list(due_map.items()):
        if now < info["due_at"]:
            continue
        del due_map[match_id]

        match = queries.get_match(match_id)
        if match is None or match["status"] != "requested":
            continue  # already answered for real in the meantime

        post = queries.get_post(match["post_id"])
        services.send_message(info["conversation_id"], post["user_id"], random.choice(_REPLIES), now=now)
        try:
            services.accept_request(match_id, now=now)
        except services.ServiceError:
            pass  # e.g. deadline somehow already passed -- leave it to the owner
