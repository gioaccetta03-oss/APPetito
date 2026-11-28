# -*- coding: utf-8 -*-
"""Offer -> Give away food."""
from datetime import datetime, time, timedelta

import streamlit as st

from backend import services
from frontend import session, timefmt
from frontend.components import offer_form
from frontend.components.header import header
from frontend.i18n import t
from ui.loading import tomato_spinner

DAYS_AHEAD = 14

session.require_login()
user = session.get_current_user()
st.session_state["mode"] = "offer"
header(t("give_food_title"), back_to="frontend/pages/offer.py", user=user, mode="offer")
offer_form.form_css()
now = datetime.now()

offer_form.label("title_q")
title = st.text_input(t("title_q"), key="food_title", placeholder=t("title_food_ph"),
                      label_visibility="collapsed")

offer_form.label("bag_q")
bag = st.text_area(t("bag_q"), key="food_bag", placeholder=t("bag_ph"), label_visibility="collapsed")

offer_form.label("tag_items")
offer_form.help_text("tag_items_help")
ingredients = offer_form.ingredient_picker("food_ingredients")
offer_form.allergen_notice(ingredients)

uploads = offer_form.photo_picker("food_photos")

offer_form.label("when")
days = [now.date() + timedelta(days=offset) for offset in range(DAYS_AHEAD)]
pickup_day = st.selectbox(t("pickup_day"), days, index=1, key="food_day",
                          format_func=lambda d: timefmt.day(datetime.combine(d, time(12, 0)), now))
from_col, to_col = st.columns(2)
start_time = from_col.time_input(t("between"), value=time(10, 0), key="food_from")
end_time = to_col.time_input(t("to_time"), value=time(18, 0), key="food_to")

offer_form.label("best_before")
best_before_note = st.text_input(t("best_before"), key="food_note", placeholder=t("best_before_ph"),
                                 label_visibility="collapsed")
best_before = st.date_input(t("earliest_best_before"), value=now.date() + timedelta(days=2),
                            min_value=now.date(), key="food_best_before")
offer_form.help_text("best_before_help")
sealed = st.checkbox(t("sealed_label"), key="food_sealed")

offer_form.label("where")
address = st.text_input(t("your_place_label"), key="food_address", placeholder=t("shared_pickup"))
offer_form.help_text("area_helper_food")

with st.expander(t("more_options")):
    quantity = st.number_input(t("quantity_label"), min_value=0.1, value=1.0, step=0.1, key="food_quantity")
    price = st.number_input(t("price_label"), min_value=0.0, value=0.0, step=0.5, key="food_price")

with st.container(key="submit_offer"):
    submitted = st.button(t("give_away_cta"), key="give_away_btn", width="stretch")

if submitted:
    if not sealed:
        st.error(t("sealed_required"))
    else:
        try:
            with tomato_spinner(t("publishing")):
                services.create_food_post(
                    user["id"], user["lat"], user["lng"], title, bag, quantity, price,
                    # good until the end of the earliest best-before day
                    datetime.combine(best_before, time(23, 59)),
                    {ingredient["id"]: 1.0 for ingredient in ingredients},
                    photo_urls=offer_form.save_photos(uploads, user["id"]), address_private=address,
                    pickup_start=datetime.combine(pickup_day, start_time),
                    pickup_end=datetime.combine(pickup_day, end_time),
                    bag_description=bag, best_before_note=best_before_note, now=now,
                )
        except services.ServiceError as error:
            st.error(str(error))
        else:
            offer_form.clear_form("food_")
            st.session_state["offer_published"] = True
            st.switch_page("frontend/pages/offer.py")
