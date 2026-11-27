# -*- coding: utf-8 -*-
"""Welcome: Seek or Offer, Food or Meal.

Shown on first access and after log-out (see app.py / session.log_out), and
reachable again at any time via the "switch Seek/Offer" link on Feed/Map.
"""
import streamlit as st

from backend import queries
from frontend import session, style
from frontend.components.impact_metrics import render_impact_metrics

session.require_login()
user = session.get_current_user()

st.title(style.APP_NAME)
st.caption(f"Hi {user['name']}! What do you need today?")

col_seek, col_offer = st.columns(2)

with col_seek:
    st.subheader("⬅️ Seek")
    st.caption("Find food before it's wasted, or a seat at someone's table.")
    seek_kind = st.radio("Seek what?", ["Food", "Meal"], horizontal=True,
                          key="welcome_seek_kind", label_visibility="collapsed")
    if st.button("Seek", type="primary", use_container_width=True):
        st.session_state["mode"] = "active"
        st.session_state["preferred_kind"] = "food" if seek_kind == "Food" else "meal"
        st.switch_page("frontend/pages/feed.py")

with col_offer:
    st.subheader("Offer ➡️")
    st.caption("Share food you won't finish, or invite others to dinner.")
    offer_kind = st.radio("Offer what?", ["Food", "Meal"], horizontal=True,
                           key="welcome_offer_kind", label_visibility="collapsed")
    if st.button("Offer", type="primary", use_container_width=True):
        st.session_state["mode"] = "active"
        st.session_state["preferred_kind"] = "food" if offer_kind == "Food" else "meal"
        st.switch_page("frontend/pages/offer.py")

st.divider()
st.subheader("🌍 Community impact so far")
kg_saved, kg_co2_avoided, euros_saved = queries.get_community_impact()
render_impact_metrics(kg_saved, kg_co2_avoided, euros_saved)
