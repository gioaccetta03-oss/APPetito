# -*- coding: utf-8 -*-
"""Home: demo login, then Offer/Seek x Food/Meal, then community impact."""
import streamlit as st

from backend import queries
from frontend import session, style
from frontend.components.impact_metrics import render_impact_metrics

st.title(style.APP_NAME)
st.caption(style.TAGLINE)

# --- login: one demo account, no real verification yet ---
if session.get_current_user_id() is None:
    demo_user = queries.get_user(session.DEMO_USER_ID)
    st.subheader("Log in")
    st.text_input("Student e-mail", value=demo_user["email"], disabled=True)
    if st.button("Log in", type="primary"):
        session.log_in()
        st.rerun()
    st.stop()

user = session.get_current_user()

st.divider()
st.caption(f"Logged in as {user['name']}")
if st.button("Log out"):
    session.log_out()
    st.rerun()

st.divider()
st.subheader(f"Hi {user['name']}! What do you need today?")

intent = st.radio("I want to...", ["Seek", "Offer"], horizontal=True)
kind_label = st.radio("Looking at...", ["Food", "Meal"], horizontal=True)
st.session_state["preferred_kind"] = "food" if kind_label == "Food" else "meal"

if st.button("Go", type="primary"):
    if intent == "Seek":
        st.switch_page("frontend/pages/explore.py")
    else:
        st.switch_page("frontend/pages/offer.py")

st.divider()
st.subheader("🌍 Community impact so far")
kg_saved, kg_co2_avoided, euros_saved = queries.get_community_impact()
render_impact_metrics(kg_saved, kg_co2_avoided, euros_saved)
