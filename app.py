# -*- coding: utf-8 -*-
"""Entry point. Keep this file at the repo root -- Streamlit Community Cloud
needs it here. All the real pages live in frontend/pages/.

Navigation is a hand-built bottom bar (mobile-app style), not Streamlit's own
sidebar nav -- see frontend/components/bottom_nav.py."""
import streamlit as st

from frontend import session, style, theming
from frontend.components.bottom_nav import render_bottom_nav

st.set_page_config(page_title=style.APP_NAME, page_icon="🍲", layout="wide")

home = st.Page("frontend/pages/home.py", title="Home", icon="🔑", default=True)
welcome = st.Page("frontend/pages/welcome.py", title="Welcome", icon="🍲")
feed = st.Page("frontend/pages/feed.py", title="Feed", icon="📋")
map_page = st.Page("frontend/pages/map.py", title="Map", icon="🗺️")
messages = st.Page("frontend/pages/messages.py", title="Messages", icon="💬")
profile = st.Page("frontend/pages/profile.py", title="Profile", icon="👤")
post_detail = st.Page("frontend/pages/post_detail.py", title="Post", icon="📄")
offer = st.Page("frontend/pages/offer.py", title="Offer", icon="🎁")
conversation = st.Page("frontend/pages/conversation.py", title="Chat", icon="💬")
public_profile = st.Page("frontend/pages/public_profile.py", title="Student", icon="👤")
settings = st.Page("frontend/pages/settings.py", title="Settings", icon="⚙️")

st.navigation(
    [home, welcome, feed, map_page, messages, profile, post_detail, offer,
     conversation, public_profile, settings],
    position="hidden",
).run()

theming.render_theme_css()
if session.get_current_user_id() is not None:
    render_bottom_nav(st.session_state.get("mode"))
