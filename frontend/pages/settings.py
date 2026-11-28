# -*- coding: utf-8 -*-
"""Settings: theme, language, location, notifications, edit profile,
privacy, about/help, log out -- reached from Profile's ⚙️ icon."""
import random
from datetime import datetime, timedelta

import streamlit as st

from backend import db, demo_bot, photos, queries, services
from backend.models import DIET_COLUMNS, USERS
from frontend import navigation_history, session, style
from frontend.components.header import header
from frontend.i18n import LANGUAGE_LABELS, t
from frontend.theme import active_colors

session.require_login()
user = session.get_current_user()

header(t("settings"), back_to=navigation_history.go_back, user=user)

colors = active_colors()
surface = "#2b2b2b" if st.session_state.get("dark_mode") else colors["white"]
st.markdown(f"""<style>
[class*="st-key-setgroup_"], .stApp [data-testid="stExpander"] {{
    background: {surface}; border-radius: 22px; padding: 0.85rem 1.1rem; gap: 0.6rem !important;
}}
[class*="st-key-setgroup_"] h3 {{ font-size: 1.1rem; padding: 0; }}
.stApp [data-testid="stExpander"] details {{ border: none; }}
</style>""", unsafe_allow_html=True)

with st.container(key="setgroup_theme"):
    st.subheader(t("set_theme"))
    st.toggle("Colour-blind friendly palette (blue / orange)", key="colorblind_theme")
    st.toggle("Dark mode (best effort)", key="dark_mode")
    st.caption(
        "Meals and food are always told apart by an icon and a label too, never by colour "
        "alone. Dark mode is best effort: a few system menus keep their own colours."
    )

with st.container(key="setgroup_language"):
    st.subheader(t("set_language"))
    st.selectbox("Language", options=list(LANGUAGE_LABELS),
                 format_func=lambda code: LANGUAGE_LABELS[code], key="language")

with st.container(key="setgroup_location"):
    st.subheader(t("set_location"))
    location_names = list(style.LOCATIONS)
    current_location = user.get("location_name") or style.DEFAULT_LOCATION
    default_index = location_names.index(current_location) if current_location in location_names else 0
    location_choice = st.selectbox("Where are you?", location_names, index=default_index)
    if location_choice != current_location:
        lat, lng = style.LOCATIONS[location_choice]
        services.update_user_location(user["id"], location_choice, lat, lng)
        st.rerun()

with st.container(key="setgroup_notifications"):
    st.subheader(t("set_notifications"))
    st.session_state.setdefault("notifications_enabled", True)
    st.toggle("Notifications (demo only -- nothing is actually sent)", key="notifications_enabled")

with st.container(key="setgroup_profile"):
    st.subheader(t("edit_profile"))
    current_needs = [column for column in DIET_COLUMNS if str(user.get(column)) == "1"]
    with st.form("edit_profile_form"):
        photo = st.file_uploader("Profile photo", type=["jpg", "jpeg", "png"])
        bio = st.text_area("Bio", value=user.get("bio", ""))
        programme = st.text_input("Year and programme", value=user.get("study_year_programme") or "",
                                  placeholder="2nd year, Engineering")
        host_tags = st.text_input("Profile tags (semicolon-separated)", value=user.get("host_tags") or "",
                                  placeholder="Vegetarian-friendly;Cooks Italian;No pets")
        interests = st.text_input("Interests (semicolon-separated)", value=user.get("interests", ""))
        languages = st.text_input("Languages (semicolon-separated)", value=user.get("languages", ""))
        allergies = st.text_input("Allergies (semicolon-separated)", value=user.get("allergies", ""))
        needs_labels = st.multiselect(
            "Diet needs", [style.DIET_LABEL[column] for column in DIET_COLUMNS],
            default=[style.DIET_LABEL[column] for column in current_needs],
        )
        if st.form_submit_button("Save profile"):
            label_to_column = {label: column for column, label in style.DIET_LABEL.items()}
            diet_needs = [label_to_column[label] for label in needs_labels]
            photo_url = photos.save_photo(photo, prefix=f"user_{user['id']}") or user.get("photo_url")
            services.update_profile(user["id"], bio, interests, languages, diet_needs, allergies,
                                     photo_url=photo_url,
                                     study_year_programme=programme, host_tags=host_tags)
            st.success("Profile updated!")
            st.rerun()

with st.container(key="setgroup_privacy"):
    st.subheader(t("set_privacy"))
    st.session_state.setdefault("privacy_approx_distance", True)
    st.toggle("Show approximate distance only", key="privacy_approx_distance")

with st.container(key="setgroup_about"):
    st.subheader(t("set_about"))
    st.write(f"**{t('app_name')}** -- {t('tagline')}")
    st.caption("Food safety: only sealed/packaged items can be offered as food posts.")
    st.caption(t("score_about"))
    st.caption(
        "Matching methodology: see docs/METHODOLOGY.md in the repository for the "
        "full breakdown of the CO2 and match-score calculations, their "
        "assumptions and their limitations."
    )

if st.button(t("logout_button")):
    session.log_out()
    st.switch_page("frontend/pages/home.py")

with st.expander(t("set_demo")):
    st.session_state.setdefault("demo_bot_enabled", True)
    st.toggle("Demo bot (auto-reply + auto-accept as NPC owners)", key="demo_bot_enabled")

    if st.button("Reset demo data"):
        db.reset_demo_store()
        st.session_state.pop("demo_bot_due", None)
        st.success("Demo data reset to the original seed.")

    if st.button("Trigger an incoming request"):
        my_open_posts = [post for post in queries.get_user_posts(user["id"]) if post["status"] == "open"]
        other_users = [row for row in db.get(USERS) if row["id"] != user["id"]]
        if not my_open_posts:
            st.warning("You have no open posts for someone to request right now.")
        else:
            post = random.choice(my_open_posts)
            requester = random.choice(other_users)
            services.request_item(post["id"], requester["id"])
            st.success(f"{requester['name']} just requested \"{post['title']}\"! Check Messages.")

    if st.button("Trigger an auto-reply now"):
        demo_bot.fire_due(now=datetime.now() + timedelta(seconds=demo_bot.AUTO_REPLY_DELAY_SECONDS + 1))
        st.success("Fired any due auto-replies.")

