# -*- coding: utf-8 -*-
"""Offer -> Host a meal."""
from datetime import datetime, time, timedelta

import streamlit as st

from backend import services
from frontend import session, timefmt
from frontend.components import offer_form
from frontend.components.header import header
from frontend.i18n import t
from ui.loading import tomato_spinner

DAYS_AHEAD = 14
MAX_SEATS = 20

session.require_login()
user = session.get_current_user()
st.session_state["mode"] = "offer"
header(t("host_meal_title"), back_to="frontend/pages/offer.py", user=user, mode="offer")
offer_form.form_css()
now = datetime.now()

offer_form.label("cooking_q")
title = st.text_input(t("cooking_q"), key="meal_title", placeholder=t("cooking_ph"),
                      label_visibility="collapsed")

offer_form.label("ingredients")
ingredients = offer_form.ingredient_picker("meal_ingredients")
offer_form.allergen_notice(ingredients)

uploads = offer_form.photo_picker("meal_photos")

offer_form.label("when")
days = [now.date() + timedelta(days=offset) for offset in range(DAYS_AHEAD)]
day_col, time_col = st.columns(2)
event_day = day_col.selectbox(t("day"), days, key="meal_day", index=0 if now.hour < 20 else 1,
                              format_func=lambda d: timefmt.day(datetime.combine(d, time(20, 0)), now))
event_time = time_col.time_input(t("time"), value=time(20, 0), key="meal_time")

st.session_state.setdefault("meal_seats", 4)


def _change_seats(step):
    st.session_state["meal_seats"] = min(MAX_SEATS, max(1, st.session_state["meal_seats"] + step))


# re-assert: this value belongs to no widget, so keep it across reruns
st.session_state["meal_seats"] = st.session_state["meal_seats"]
with st.container(key="seats", horizontal=True, vertical_alignment="center", gap="small"):
    st.markdown(f'<div class="apt-label" style="margin:0;">{t("seats_for_guests")}</div>', unsafe_allow_html=True)
    with st.container(key="seats_minus", width="content"):
        st.button("−", key="seats_minus_btn", on_click=_change_seats, args=(-1,))
    st.markdown(f'<div class="apt-label" style="margin:0;">{st.session_state["meal_seats"]}</div>',
                unsafe_allow_html=True, width="content")
    with st.container(key="seats_plus", width="content"):
        st.button("＋", key="seats_plus_btn", on_click=_change_seats, args=(1,))

offer_form.label("where")
address = st.text_input(t("your_place_label"), key="meal_address", placeholder=t("shared_guests"))
offer_form.help_text("area_helper_meal")

with st.expander(t("more_options")):
    price = st.number_input(t("price_label"), min_value=0.0, value=0.0, step=0.5, key="meal_price")

with st.container(key="submit_offer"):
    submitted = st.button(t("set_table_cta"), key="set_table_btn", width="stretch")

if submitted:
    event_at = datetime.combine(event_day, event_time)
    if event_at <= now:
        st.error(t("time_passed"))
    else:
        try:
            with tomato_spinner(t("publishing")):
                services.create_meal_post(
                    user["id"], user["lat"], user["lng"], title, "", event_at,
                    st.session_state["meal_seats"], price,
                    {ingredient["id"]: 1.0 for ingredient in ingredients},
                    photo_urls=offer_form.save_photos(uploads, user["id"]), address_private=address, now=now,
                )
        except services.ServiceError as error:
            st.error(str(error))
        else:
            offer_form.clear_form("meal_")
            st.session_state["offer_published"] = True
            st.switch_page("frontend/pages/offer.py")
