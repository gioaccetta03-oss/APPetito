# -*- coding: utf-8 -*-
"""Post detail: full info, "why this match?", and the Reserve button."""
from datetime import datetime

import streamlit as st

from backend import impact, queries, scoring, services
from frontend import session, style
from frontend.components.diet_badges import render_diet_badges
from frontend.components.impact_metrics import render_impact_metrics
from frontend.components.score_breakdown import render_score_breakdown

session.require_login()
user = session.get_current_user()
now = datetime.now()

post_id = st.session_state.get("selected_post_id")
if not post_id:
    st.info("Pick an item from Explore first.")
    st.stop()

post = queries.get_post_detail(post_id)
if post is None:
    st.error("This post no longer exists.")
    st.stop()

st.title(f"{style.KIND_EMOJI[post['kind']]} {post['title']}")
rating_text = f" · ⭐ {post['owner_rating']}" if post.get("owner_rating") else ""
st.caption(f"by {post['owner']['name']}{rating_text}")
st.write(post["description"])

render_diet_badges(post["ingredients"])
if post["ingredients"]:
    with st.expander("Ingredients"):
        for ingredient in post["ingredients"]:
            st.write(f"- {ingredient['name']}")

score, components = scoring.match_score(user, post["owner"], post, now, owner_rating=post["owner_rating"])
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
    can_reserve = post["status"] == "open" and not is_own_post
    if st.button("✅ Reserve this item", disabled=not can_reserve, type="primary"):
        try:
            services.reserve_food(post_id, user["id"], now=now)
            st.session_state["celebration"] = {"post_id": post_id, "kind": "food"}
            st.rerun()
        except services.ServiceError as error:
            st.error(str(error))
else:
    meal = post["meal"]
    price = float(meal["price_eur"])
    price_text = "Free" if price == 0 else f"{price:.2f} EUR"
    st.subheader(
        f"{price_text} · {post['event_at'].strftime('%a %d %b, %H:%M')} "
        f"· {meal['seats_left']} seats left"
    )
    can_request = post["status"] == "open" and int(meal["seats_left"]) > 0 and not is_own_post
    if st.button("🙋 Request a seat", disabled=not can_request, type="primary"):
        try:
            services.request_seat(post_id, user["id"], now=now)
            st.session_state["celebration"] = {"post_id": post_id, "kind": "meal"}
            st.rerun()
        except services.ServiceError as error:
            st.error(str(error))

celebration = st.session_state.get("celebration")
if celebration and celebration["post_id"] == post_id:
    st.balloons()
    if celebration["kind"] == "food":
        st.success("You're in! 🎉 This item is yours.")
        kg, co2, euros = impact.impact_for_kg(post["food"]["quantity_kg"], post["ingredients"])
    else:
        st.success("Request sent! The host will confirm soon.")
        kg, co2, euros = impact.impact_for_meal_seat(post["ingredients"])

    st.write(f"📧 Contact the owner at: {post['owner']['email']}")
    st.info("Remember to meet in a common area on campus to hand it over.")
    st.subheader("Impact of this item")
    render_impact_metrics(kg, co2, euros)

    if st.button("Back to Explore"):
        del st.session_state["celebration"]
        st.switch_page("frontend/pages/explore.py")
