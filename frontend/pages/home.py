# -*- coding: utf-8 -*-
"""Home: demo login, then Offer/Seek x Food/Meal, then community impact."""
import streamlit as st

from backend import db, queries
from backend.models import USERS
from frontend import session, style
from frontend.components.impact_metrics import render_impact_metrics

st.title(style.APP_NAME)
st.caption(style.TAGLINE)

# --- demo login: pick yourself from the list of fake students ---
users = db.get(USERS)
user_id_by_label = {f"{u['name']} ({u['email']})": u["id"] for u in users}
labels = list(user_id_by_label)

current_user_id = session.get_current_user_id()
default_index = 0
for i, user_id in enumerate(user_id_by_label.values()):
    if user_id == current_user_id:
        default_index = i
        break

chosen_label = st.selectbox("Log in as (demo student)", labels, index=default_index)
session.set_current_user_id(user_id_by_label[chosen_label])
user = session.get_current_user()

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
