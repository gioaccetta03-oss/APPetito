# -*- coding: utf-8 -*-
"""Another student's profile -- reached by tapping their name anywhere in the app."""
from datetime import datetime

import streamlit as st

from backend import queries
from frontend import navigation_history, session
from frontend.components.header import header
from frontend.components.post_card import card_css, offer_card
from frontend.components.profile_view import render_profile
from frontend.i18n import t

session.require_login()
viewer = session.get_current_user()
header(t("nav_profile"), back_to=navigation_history.back_page("public_profile"), user=viewer,
       show_avatar=False, center_title=True)

viewed_user_id = st.session_state.get("viewed_user_id")
if not viewed_user_id:
    st.info("Pick a profile to view first.")
    st.stop()
if str(viewed_user_id) == str(viewer["id"]):
    st.switch_page("frontend/pages/profile.py")

person = queries.get_user(viewed_user_id)
if person is None:
    st.error("This student no longer exists.")
    st.stop()

render_profile(viewer, person)

open_posts = [post for post in queries.get_user_posts(person["id"]) if post["status"] == "open" and not queries.is_past(post, datetime.now())]
if open_posts:
    st.subheader(t("open_offers"))
    card_css()
    for post in open_posts:
        offer_card(viewer, post)
