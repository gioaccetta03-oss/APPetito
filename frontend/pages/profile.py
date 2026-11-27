# -*- coding: utf-8 -*-
"""Profile: my posts, requests to answer, my reservations, reviews, personal impact."""
from datetime import datetime

import streamlit as st

from backend import queries, services
from backend.models import MATCH_ACCEPTED
from frontend import session
from frontend.components.impact_metrics import render_impact_metrics

session.require_login()
user = session.get_current_user()
now = datetime.now()

st.title(f"👤 {user['name']}")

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

tab_posts, tab_requests, tab_reservations, tab_reviews = st.tabs(
    ["My posts", "Requests to answer", "My reservations", "Reviews received"]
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

with tab_requests:
    pending = queries.get_pending_requests_for_owner(user["id"])
    if not pending:
        st.info("No pending requests right now.")
    for match in pending:
        post = queries.get_post_detail(match["post_id"])
        requester = queries.get_user(match["requester_id"])
        deadline = services.request_deadline(match, post)
        past_deadline = now > deadline

        st.markdown(f"**{requester['name']}** wants a seat at **{post['title']}**")
        st.caption(f"Answer by {deadline.strftime('%a %d %b, %H:%M')}"
                   + (" — deadline passed" if past_deadline else ""))
        cols = st.columns(2)
        if cols[0].button("Accept", key=f"accept_{match['id']}", disabled=past_deadline):
            try:
                services.accept_request(match["id"], now=now)
                st.rerun()
            except services.ServiceError as error:
                st.error(str(error))
        if cols[1].button("Decline", key=f"decline_{match['id']}"):
            services.decline_request(match["id"], now=now)
            st.rerun()
        st.divider()

with tab_reservations:
    my_matches = queries.get_matches_requested_by(user["id"])
    if not my_matches:
        st.info("You haven't reserved anything yet.")
    for match in my_matches:
        post = queries.get_post_detail(match["post_id"])
        st.markdown(f"**{post['title']}** — status: {match['status']}")
        if match["status"] == MATCH_ACCEPTED:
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
