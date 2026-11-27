# -*- coding: utf-8 -*-
"""One reusable way to show a user's avatar + name (+ rating) that opens
their public profile -- used everywhere a name appears: Feed cards, Map,
post detail, chat, Messages, reviews.
"""
import streamlit as st

from backend import queries
from frontend.components.avatar import avatar_html


def render_user_link(user, context, show_rating=True, avatar_size=32):
    """`context` just has to be unique per place this is called from on a
    page (e.g. "card_12", "chat_header"), so button keys never collide."""
    if user is None:
        st.write("Unknown user")
        return

    label = user["name"]
    if show_rating:
        rating = queries.get_user_rating(user["id"])
        label += f" ⭐ {rating}" if rating else " (new user)"

    col_avatar, col_button = st.columns([1, 6], vertical_alignment="center")
    with col_avatar:
        st.markdown(avatar_html(user, size=avatar_size), unsafe_allow_html=True)
    with col_button:
        if st.button(label, key=f"user_link_{context}_{user['id']}"):
            st.session_state["viewed_user_id"] = user["id"]
            st.switch_page("frontend/pages/public_profile.py")
