# -*- coding: utf-8 -*-
"""Welcome: Seek or Offer, Food or Meal.

Shown on first access and after log-out (see app.py / session.log_out), and
reachable again at any time via the "switch Seek/Offer" link on Feed/Map.
"""
import streamlit as st

from backend import queries
from frontend import session
from frontend.components.impact_metrics import render_impact_metrics
from frontend.i18n import t

session.require_login()
user = session.get_current_user()

st.title(t("app_name"))
st.caption(t("welcome_greeting", name=user["name"]))

col_seek, col_offer = st.columns(2)

with col_seek:
    st.subheader(f"⬅️ {t('welcome_seek_title')}")
    st.caption(t("welcome_seek_caption"))
    seek_kind = st.radio("Seek what?", [t("food"), t("meal")], horizontal=True,
                          key="welcome_seek_kind", label_visibility="collapsed")
    if st.button(t("welcome_seek_title"), type="primary", use_container_width=True):
        st.session_state["mode"] = "active"
        st.session_state["preferred_kind"] = "food" if seek_kind == t("food") else "meal"
        st.switch_page("frontend/pages/feed.py")

with col_offer:
    st.subheader(f"{t('welcome_offer_title')} ➡️")
    st.caption(t("welcome_offer_caption"))
    offer_kind = st.radio("Offer what?", [t("food"), t("meal")], horizontal=True,
                           key="welcome_offer_kind", label_visibility="collapsed")
    if st.button(t("welcome_offer_title"), type="primary", use_container_width=True):
        st.session_state["mode"] = "active"
        st.session_state["preferred_kind"] = "food" if offer_kind == t("food") else "meal"
        st.switch_page("frontend/pages/offer.py")

st.divider()
st.subheader(f"🌍 {t('community_impact')}")
kg_saved, kg_co2_avoided, euros_saved = queries.get_community_impact()
render_impact_metrics(kg_saved, kg_co2_avoided, euros_saved)
