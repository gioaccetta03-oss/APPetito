# -*- coding: utf-8 -*-
import streamlit as st

from frontend import photos, style
from frontend.components.diet_badges import render_diet_badges
from frontend.components.user_link import render_user_link
from frontend.distance import format_distance


def render_post_card(post, distance_km=None, score=None):
    """One compact card in the Feed list. Returns True if its "View" button was clicked."""
    owner = post.get("owner")
    with st.container(border=True):
        left, right = st.columns([5, 2])
        with left:
            emoji = style.KIND_EMOJI.get(post["kind"], "")
            st.markdown(f"**{emoji} {post['title']}**")
            render_user_link(owner, context=f"card_{post['id']}")

            if post["kind"] == "food" and post.get("food"):
                price = float(post["food"]["price_eur"])
                price_text = "Free" if price == 0 else f"{price:.2f} EUR"
                st.caption(f"{price_text} · expires {post['expiry_at'].strftime('%a %H:%M')}")
            elif post.get("meal"):
                price = float(post["meal"]["price_eur"])
                price_text = "Free" if price == 0 else f"{price:.2f} EUR"
                st.caption(
                    f"{price_text} · {post['event_at'].strftime('%a %d %b, %H:%M')} "
                    f"· {post['meal']['seats_left']} seats left"
                )

            if distance_km is not None:
                st.caption(f"📍 {format_distance(distance_km)} from you")

            render_diet_badges(post["ingredients"])
        with right:
            photos.render_post_image(post.get("photo_url"))
            if score is not None:
                st.metric("Match", f"{score:.0f}%")
            clicked = st.button("View", key=f"view_{post['id']}", use_container_width=True)
    return clicked
