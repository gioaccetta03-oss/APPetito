# -*- coding: utf-8 -*-
"""Map: the same filtered posts as Feed, plotted around you."""
from datetime import datetime

import pandas as pd
import streamlit as st

from frontend import filters, session

session.require_login()
if st.session_state.get("mode") != "active":
    st.info("Choose Seek or Offer from Welcome first.")
    st.page_link("frontend/pages/welcome.py", label="🍲 Go to Welcome")
    st.stop()

user = session.get_current_user()
now = datetime.now()

st.page_link("frontend/pages/welcome.py", label="🍲 APPetito — switch Seek/Offer")
st.title("🗺️ Map")

filter_values = filters.render_filters(st.session_state.get("preferred_kind", "food"))
rows = filters.compute_rows(user, filter_values, now)

points = [{"lat": float(row["post"]["owner"]["lat"]), "lon": float(row["post"]["owner"]["lng"])}
          for row in rows]
points.append({"lat": float(user["lat"]), "lon": float(user["lng"])})
st.map(pd.DataFrame(points))

if not rows:
    st.info("No posts match your filters right now. Try widening them!")
