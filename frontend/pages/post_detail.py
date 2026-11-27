# -*- coding: utf-8 -*-
"""Post detail: full info, "why this match?", and the Request button.

Requesting opens a conversation and sends you straight there -- see
backend/services.request_item() and frontend/pages/conversation.py.
"""
from datetime import datetime

import streamlit as st

from backend import demo_bot, queries, scoring, services
from frontend import photos, session, style
from frontend.components.diet_badges import render_diet_badges
from frontend.components.header import header
from frontend.components.score_breakdown import render_score_breakdown
from frontend.components.user_link import render_user_link
from frontend.i18n import t

session.require_login()
user = session.get_current_user()
now = datetime.now()
back_page = "feed" if st.session_state.get("mode") == "seek" else "welcome"
header(t("post_detail_title"), back_to=f"frontend/pages/{back_page}.py", user=user)

post_id = st.session_state.get("selected_post_id")
if not post_id:
    st.info("Pick an item from the Feed first.")
    st.stop()

post = queries.get_post_detail(post_id)
if post is None:
    st.error("This post no longer exists.")
    st.stop()

st.title(f"{style.KIND_EMOJI[post['kind']]} {post['title']}")
photos.render_post_image(post.get("photo_url"))
render_user_link(post["owner"], context="post_detail_owner")
st.write(post["description"])

render_diet_badges(post["ingredients"])
if post["ingredients"]:
    with st.expander("Ingredients"):
        for ingredient in post["ingredients"]:
            st.write(f"- {ingredient['name']}")

community_mean_rating = queries.get_community_mean_rating()
score, components = scoring.match_score(
    user, post["owner"], post, now,
    owner_rating=post["owner_rating"], owner_rating_count=post["owner_rating_count"],
    community_mean_rating=community_mean_rating,
)
render_score_breakdown(score, components)

st.divider()

is_own_post = str(post["user_id"]) == str(user["id"])
if is_own_post:
    st.info("This is your own post.")

if post["kind"] == "food":
    food = post["food"]
    price = float(food["price_eur"])
    price_text = "Free" if price == 0 else f"{price:.2f} EUR"
    st.subheader(f"{price_text} · {food['quantity_kg']} kg · expires {post['expiry_at'].strftime('%a %d %b, %H:%M')}")
    can_request = post["status"] == "open" and not is_own_post
else:
    meal = post["meal"]
    price = float(meal["price_eur"])
    price_text = "Free" if price == 0 else f"{price:.2f} EUR"
    st.subheader(
        f"{price_text} · {post['event_at'].strftime('%a %d %b, %H:%M')} "
        f"· {meal['seats_left']} seats left"
    )
    can_request = post["status"] == "open" and int(meal["seats_left"]) > 0 and not is_own_post

if st.button("\U0001f64b Request", disabled=not can_request, type="primary"):
    try:
        match, conversation = services.request_item(post_id, user["id"], now=now)
        # The owner is always an NPC here (you can't request your own post),
        # so the demo bot plays their side -- see backend/demo_bot.py.
        demo_bot.schedule_reply(match["id"], conversation["id"], now=now)
        st.session_state["selected_conversation_id"] = conversation["id"]
        st.switch_page("frontend/pages/conversation.py")
    except services.ServiceError as error:
        st.error(str(error))
