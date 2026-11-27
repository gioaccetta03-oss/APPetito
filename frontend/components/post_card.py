# -*- coding: utf-8 -*-
import streamlit as st

from frontend import style
from frontend.components.diet_badges import render_diet_badges


def render_post_card(post, distance_km=None, score=None):
    """One compact card in the Explore list. Returns True if its "View" button was clicked."""
    owner = post.get("owner") or {}
    with st.container(border=True):
        left, right = st.columns([5, 2])
        with left:
            emoji = style.KIND_EMOJI.get(post["kind"], "")
            st.markdown(f"**{emoji} {post['title']}**")
            rating_text = f" · ⭐ {post['owner_rating']}" if post.get("owner_rating") else ""
            st.caption(f"by {owner.get('name', 'Unknown')}{rating_text}")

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
                st.caption(f"📍 {distance_km:.1f} km from you")

            render_diet_badges(post["ingredients"])
        with right:
            if score is not None:
                st.metric("Match", f"{score:.0f}%")
            clicked = st.button("View", key=f"view_{post['id']}", use_container_width=True)
    return clicked
