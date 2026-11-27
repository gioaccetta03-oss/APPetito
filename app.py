# -*- coding: utf-8 -*-
"""Entry point. Keep this file at the repo root -- Streamlit Community Cloud
needs it here. All the real pages live in frontend/pages/."""
import streamlit as st

from frontend import style

st.set_page_config(page_title=style.APP_NAME, page_icon="🍲", layout="wide")

home = st.Page("frontend/pages/home.py", title="Home", icon="🏠", default=True)
explore = st.Page("frontend/pages/explore.py", title="Explore", icon="🔍")
post_detail = st.Page("frontend/pages/post_detail.py", title="Post", icon="📄")
offer = st.Page("frontend/pages/offer.py", title="Offer", icon="🎁")
profile = st.Page("frontend/pages/profile.py", title="Profile", icon="👤")

st.navigation([home, explore, post_detail, offer, profile]).run()
