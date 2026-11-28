# -*- coding: utf-8 -*-
"""Entry point. Keep this file at the repo root -- Streamlit Community Cloud
needs it here. All the real pages live in frontend/pages/.

Navigation is a hand-built bottom bar (mobile-app style), not Streamlit's own
sidebar nav -- see frontend/components/bottom_nav.py."""
import streamlit as st

from frontend import navigation_history, session
from frontend.components.bottom_nav import render_bottom_nav
from frontend.filters import keep_filter_state
from frontend.i18n import t
from frontend.theme import inject_global_css

st.set_page_config(page_title=t("app_name"), page_icon="assets/tomato.png", layout="centered")

home = st.Page("frontend/pages/home.py", title="Home", icon="\U0001f511", default=True, url_path="home")
signup = st.Page("frontend/pages/signup.py", title="Sign up", icon="\U0001f6c2", url_path="signup")
welcome = st.Page("frontend/pages/welcome.py", title="Welcome", icon="\U0001f345", url_path="welcome")
feed = st.Page("frontend/pages/feed.py", title="Feed", icon="\U0001f4cb", url_path="feed")
map_page = st.Page("frontend/pages/map.py", title="Map", icon="\U0001f5fa️", url_path="map")
messages = st.Page("frontend/pages/messages.py", title="Messages", icon="\U0001f4ac", url_path="messages")
profile = st.Page("frontend/pages/profile.py", title="Profile", icon="\U0001f464", url_path="profile")
post_detail = st.Page("frontend/pages/post_detail.py", title="Post", icon="\U0001f4c4", url_path="post_detail")
offer = st.Page("frontend/pages/offer.py", title="Offer", icon="\U0001f381", url_path="offer")
host_meal = st.Page("frontend/pages/host_meal.py", title="Host a meal", url_path="host_meal")
give_food = st.Page("frontend/pages/give_food.py", title="Give away food", url_path="give_food")
conversation = st.Page("frontend/pages/conversation.py", title="Chat", icon="\U0001f4ac", url_path="conversation")
public_profile = st.Page("frontend/pages/public_profile.py", title="Student", icon="\U0001f464",
                          url_path="public_profile")
settings = st.Page("frontend/pages/settings.py", title="Settings", icon="⚙️", url_path="settings")

current_page = st.navigation(
    [home, signup, welcome, feed, map_page, messages, profile, post_detail, offer, host_meal, give_food,
     conversation, public_profile, settings],
    position="hidden",
)
# Global CSS and the bar are drawn BEFORE the page runs: a page that calls
# st.stop() would otherwise be left unstyled and without navigation.
inject_global_css()
keep_filter_state()
navigation_history.record(current_page.url_path)
if session.get_current_user_id() is not None:
    # Welcome is where a mode gets picked, so its bar is always the 2-tab one.
    render_bottom_nav(
        None if current_page.url_path == "welcome" else st.session_state.get("mode"),
        current_page.url_path,
        user_id=session.get_current_user_id(),
    )

current_page.run()
