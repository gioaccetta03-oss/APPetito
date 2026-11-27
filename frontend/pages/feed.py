# -*- coding: utf-8 -*-
"""Feed: a filterable, sortable list of open posts."""
from datetime import datetime

import streamlit as st

from backend import services
from frontend import filters, session
from frontend.components.post_card import render_post_card

session.require_login()
if st.session_state.get("mode") != "active":
    st.info("Choose Seek or Offer from Welcome first.")
    st.page_link("frontend/pages/welcome.py", label="🍲 Go to Welcome")
    st.stop()

user = session.get_current_user()
now = datetime.now()

st.page_link("frontend/pages/welcome.py", label="🍲 APPetito — switch Seek/Offer")
st.title("📋 Feed")

filter_values = filters.render_filters(st.session_state.get("preferred_kind", "food"))
rows = filters.compute_rows(user, filter_values, now)

if not rows:
    st.info("No posts match your filters right now. Try widening them!")
for row in rows:
    if render_post_card(row["post"], distance_km=row["distance_km"], score=row["score"]):
        st.session_state["selected_post_id"] = row["post"]["id"]
        services.log_view(user["id"], row["post"]["id"], now=now)
        st.switch_page("frontend/pages/post_detail.py")
