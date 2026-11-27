# -*- coding: utf-8 -*-
"""Map: the same filtered posts as Feed, plotted around you, with a list
underneath (Streamlit's st.map has no rich popups, so the list is where
names, ratings and match scores actually show)."""
from datetime import datetime

import pandas as pd
import streamlit as st

from backend import services
from frontend import filters, session
from frontend.components.header import header
from frontend.components.post_card import render_post_card
from frontend.i18n import t

session.require_login()
user = session.get_current_user()
header(t("nav_map"), back_to="frontend/pages/welcome.py", user=user)
if st.session_state.get("mode") != "seek":
    st.info("Choose Seek or Offer from Welcome first.")
    st.page_link("frontend/pages/welcome.py", label="🍲 Go to Welcome")
    st.stop()

now = datetime.now()

filter_values = filters.render_filters(st.session_state.get("preferred_kind", "food"))
rows = filters.compute_rows(user, filter_values, now)

points = [{"lat": float(row["post"]["owner"]["lat"]), "lon": float(row["post"]["owner"]["lng"])}
          for row in rows]
points.append({"lat": float(user["lat"]), "lon": float(user["lng"])})
st.map(pd.DataFrame(points))

st.divider()
if not rows:
    st.info("No posts match your filters right now. Try widening them!")
for row in rows:
    if render_post_card(row["post"], distance_km=row["distance_km"], score=row["score"]):
        st.session_state["selected_post_id"] = row["post"]["id"]
        services.log_view(user["id"], row["post"]["id"], now=now)
        st.switch_page("frontend/pages/post_detail.py")
