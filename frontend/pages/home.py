# -*- coding: utf-8 -*-
"""Home: the login screen. One demo account, no real verification yet --
structured so a real student-e-mail check could be plugged into log_in()
later without touching any other page."""
import streamlit as st

from backend import queries
from frontend import session
from frontend.i18n import t

st.title(t("app_name"))
st.caption(t("logo_tagline"))

if session.get_current_user_id() is not None:
    st.switch_page("frontend/pages/welcome.py")

demo_user = queries.get_user(session.DEMO_USER_ID)
st.subheader(t("login_title"))
st.text_input(t("login_email_label"), value=demo_user["email"], disabled=True)
if st.button(t("login_button"), type="primary"):
    session.log_in()
    st.switch_page("frontend/pages/welcome.py")
