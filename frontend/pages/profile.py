# -*- coding: utf-8 -*-
"""Your own profile: the public layout plus Edit profile, your offers, your
requests and your personal impact.

Requests are answered from the chat or from Offer home; reviews are written
from the Feed.
"""
from datetime import datetime

import streamlit as st

from backend import queries
from frontend import navigation_history, session
from frontend.components.header import header
from frontend.components.impact_metrics import render_impact_metrics
from frontend.components.network import render_network
from frontend.components.post_card import open_detail
from frontend.components.profile_view import render_profile
from frontend.i18n import t

session.require_login()
user = session.get_current_user()
header(t("nav_profile"), back_to=navigation_history.go_back, user=user, show_avatar=False,
       center_title=True)

if st.session_state.pop("just_published", False):
    st.success("Your post is live! \U0001f389")
    st.balloons()

render_profile(user, user)
render_network(user)

with st.expander(t("my_offers")):
    posts = queries.get_user_posts(user["id"])
    if not posts:
        st.caption(t("no_offers"))
    for post in posts:
        text_col, button_col = st.columns([4, 1], vertical_alignment="center")
        text_col.markdown(f"**{post['title']}** · {t('status_' + post['status'])}")
        if button_col.button(t("view"), key=f"offer_view_{post['id']}"):
            open_detail(user, post, datetime.now())

with st.expander(t("my_requests")):
    matches = queries.get_matches_requested_by(user["id"])
    if not matches:
        st.caption(t("no_requests"))
    for match in matches:
        post = queries.get_post(match["post_id"])
        conversation = queries.get_conversation_for_match(match["id"])
        text_col, button_col = st.columns([4, 1], vertical_alignment="center")
        text_col.markdown(f"**{post['title']}** · {t('status_' + match['status'])}")
        if conversation and button_col.button(t("view"), key=f"request_view_{match['id']}"):
            st.session_state["selected_conversation_id"] = conversation["id"]
            st.switch_page("frontend/pages/conversation.py")

with st.expander(t("personal_impact")):
    render_impact_metrics(*queries.user_total_impact(user["id"]))
