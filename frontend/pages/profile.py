# -*- coding: utf-8 -*-
"""Profile: my posts, my reservations, reviews, personal impact.

Requests are answered from the chat now (see conversation.py) -- there is no
separate "requests to answer" tab here any more.
"""
from datetime import datetime

import streamlit as st

from backend import queries, services
from backend.models import MATCH_ACCEPTED, MATCH_DONE
from frontend import photos, session
from frontend.components.impact_metrics import render_impact_metrics

session.require_login()
user = session.get_current_user()
now = datetime.now()

col_title, col_settings = st.columns([6, 1])
with col_title:
    photos.render_avatar(user.get("photo_url"), width=96)
    st.title(f"👤 {user['name']}")
with col_settings:
    if st.button("⚙️", key="open_settings", help="Settings"):
        st.switch_page("frontend/pages/settings.py")

if st.session_state.pop("just_published", False):
    st.success("Your post is live! 🎉")
    st.balloons()

rating = queries.get_user_rating(user["id"])
st.caption(f"⭐ {rating}/5" if rating else "No reviews yet")
if user.get("bio"):
    st.write(user["bio"])

st.subheader("🌍 Your personal impact")
kg, co2, euros = queries.get_user_impact(user["id"])
render_impact_metrics(kg, co2, euros)

tab_posts, tab_reservations, tab_reviews = st.tabs(
    ["My posts", "My reservations", "Reviews received"]
)

with tab_posts:
    posts = queries.get_user_posts(user["id"])
    if not posts:
        st.info("You haven't posted anything yet.")
    for post in posts:
        st.markdown(f"**{post['title']}** — status: {post['status']}")
        for match in queries.get_matches_for_post(post["id"]):
            if match["status"] != MATCH_ACCEPTED:
                continue
            requester = queries.get_user(match["requester_id"])
            cols = st.columns([3, 1])
            cols[0].write(f"Reserved by {requester['name'] if requester else 'someone'}")
            if cols[1].button("Mark done", key=f"done_{match['id']}"):
                services.mark_done(match["id"])
                st.rerun()
        st.divider()

with tab_reservations:
    my_matches = queries.get_matches_requested_by(user["id"])
    if not my_matches:
        st.info("You haven't reserved anything yet.")
    for match in my_matches:
        post = queries.get_post_detail(match["post_id"])
        st.markdown(f"**{post['title']}** — status: {match['status']}")
        if match["status"] in (MATCH_ACCEPTED, MATCH_DONE):
            owner = post["owner"]
            review = queries.get_review_for_match(match["id"], user["id"])
            if review:
                st.caption(f"You rated this {review['rating']}/5")
            else:
                with st.form(f"review_form_{match['id']}"):
                    rating_value = st.slider("Rating", 1, 5, 5, key=f"rating_{match['id']}")
                    comment = st.text_area("Comment", key=f"comment_{match['id']}")
                    if st.form_submit_button("Leave review"):
                        services.leave_review(match["id"], user["id"], owner["id"], rating_value, comment, now=now)
                        st.rerun()
        st.divider()

with tab_reviews:
    reviews = queries.get_user_reviews(user["id"])
    if not reviews:
        st.info("No reviews yet.")
    for review in reviews:
        reviewer = queries.get_user(review["reviewer_id"])
        st.write(f"⭐ {review['rating']}/5 from {reviewer['name'] if reviewer else 'someone'}")
        if review.get("comment"):
            st.caption(review["comment"])
