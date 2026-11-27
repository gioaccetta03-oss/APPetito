# -*- coding: utf-8 -*-
"""A read-only view of another student's profile -- reached by tapping their
name anywhere in the app (see frontend/components/user_link.py)."""
import streamlit as st

from backend import queries, scoring
from frontend import photos, session, style
from frontend.components.header import header
from frontend.components.impact_metrics import render_impact_metrics
from frontend.components.post_card import render_post_card
from frontend.i18n import t

session.require_login()
back_page = "feed" if st.session_state.get("mode") == "seek" else "welcome"
header(t("nav_profile"), back_to=f"frontend/pages/{back_page}.py", user=session.get_current_user(),
       show_avatar=False, center_title=True)

viewed_user_id = st.session_state.get("viewed_user_id")
if not viewed_user_id:
    st.info("Pick a profile to view first.")
    st.stop()

user = queries.get_user(viewed_user_id)
if user is None:
    st.error("This student no longer exists.")
    st.stop()

photos.render_avatar(user.get("photo_url"), width=96)
st.title(f"\U0001f464 {user['name']}")
rating = queries.get_user_rating(user["id"])
st.caption(f"⭐ {rating}/5" if rating else "New user -- no reviews yet")
if user.get("university"):
    st.caption(user["university"])

col_lang, col_interests = st.columns(2)
col_lang.write(f"**Languages:** {(user.get('languages') or '').replace(';', ', ') or '-'}")
col_interests.write(f"**Interests:** {(user.get('interests') or '').replace(';', ', ') or '-'}")

needed_diets = scoring.user_needed_diets(user)
if needed_diets:
    st.caption("Diet needs: " + ", ".join(style.DIET_LABEL[column] for column in needed_diets))

if user.get("bio"):
    st.write(user["bio"])

st.divider()
st.subheader("\U0001f30d Impact so far")
kg, co2, euros = queries.get_user_impact(user["id"])
render_impact_metrics(kg, co2, euros)

st.divider()
st.subheader("Open offers")
open_posts = [post for post in queries.get_user_posts(user["id"]) if post["status"] == "open"]
if not open_posts:
    st.info(f"{user['name']} has no open offers right now.")
for post in open_posts:
    if render_post_card(post, distance_km=None, score=None):
        st.session_state["selected_post_id"] = post["id"]
        st.switch_page("frontend/pages/post_detail.py")

st.divider()
st.subheader("Reviews")
reviews = queries.get_user_reviews(user["id"])
if not reviews:
    st.info("No reviews yet.")
for review in reviews:
    reviewer = queries.get_user(review["reviewer_id"])
    st.write(f"⭐ {review['rating']}/5 from {reviewer['name'] if reviewer else 'someone'}")
    if review.get("comment"):
        st.caption(review["comment"])
