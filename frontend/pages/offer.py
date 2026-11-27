# -*- coding: utf-8 -*-
"""Offer: create a food post or a meal invitation."""
from datetime import date, datetime, time, timedelta

import streamlit as st

from backend import db, photos, services
from backend.models import INGREDIENTS, KIND_FOOD, KIND_MEAL
from frontend import session
from frontend.components.diet_badges import render_diet_badges
from frontend.components.header import header
from frontend.i18n import t

session.require_login()
user = session.get_current_user()

header(t("welcome_offer_title"), back_to="frontend/pages/welcome.py", user=user, mode="offer")

default_kind = st.session_state.get("preferred_kind", "food")
kind_label = st.radio("What are you offering?", ["Food", "Meal"], horizontal=True,
                       index=0 if default_kind == "food" else 1)
kind = KIND_FOOD if kind_label == "Food" else KIND_MEAL

ingredients = db.get(INGREDIENTS)
ingredient_by_name = {row["name"]: row for row in ingredients}
chosen_names = st.multiselect("Ingredients", list(ingredient_by_name))
chosen_ingredients = [ingredient_by_name[name] for name in chosen_names]

ingredient_weights = {}
if chosen_ingredients:
    st.caption("This dish looks compatible with:")
    render_diet_badges(chosen_ingredients)
    st.caption(
        "Roughly how much of each, relative to the others? (equal by "
        "default -- used to weight the CO2 estimate, e.g. a little beef and "
        "a lot of rice)"
    )
    weight_cols = st.columns(len(chosen_ingredients))
    for col, ingredient in zip(weight_cols, chosen_ingredients):
        with col:
            ingredient_weights[ingredient["id"]] = st.number_input(
                ingredient["name"], min_value=0.1, value=1.0, step=0.5,
                key=f"weight_{ingredient['id']}",
            )

with st.form("offer_form", clear_on_submit=True):
    title = st.text_input("Title", placeholder="e.g. 3 yogurts expiring tomorrow")
    description = st.text_area("Description")
    photo = st.file_uploader("Photo (optional)", type=["jpg", "jpeg", "png"])

    sealed = False
    if kind == KIND_FOOD:
        quantity_kg = st.number_input("Quantity (kg)", min_value=0.1, value=1.0, step=0.1)
        price_eur = st.number_input("Price (EUR, 0 = free)", min_value=0.0, value=0.0, step=0.5)
        expiry_date = st.date_input("Expiry date", value=date.today() + timedelta(days=1))
        expiry_time = st.time_input("Expiry time", value=time(20, 0))
        sealed = st.checkbox("The food is sealed / packaged (required for food safety)")
    else:
        event_date = st.date_input("Event date", value=date.today() + timedelta(days=1))
        event_time = st.time_input("Event time", value=time(19, 0))
        seats_total = st.number_input("Seats available", min_value=1, value=2, step=1)
        price_eur = st.number_input("Price (EUR, 0 = free)", min_value=0.0, value=0.0, step=0.5)

    submitted = st.form_submit_button("Post it!")

if submitted:
    try:
        photo_url = photos.save_photo(photo, prefix=f"post_{user['id']}")
        if kind == KIND_FOOD:
            if not sealed:
                raise services.ServiceError("Food posts must be sealed/packaged for food safety.")
            expiry_at = datetime.combine(expiry_date, expiry_time)
            services.create_food_post(
                user["id"], user["lat"], user["lng"], title, description,
                quantity_kg, price_eur, expiry_at,
                ingredient_weights,
                photo_url=photo_url,
            )
        else:
            event_at = datetime.combine(event_date, event_time)
            services.create_meal_post(
                user["id"], user["lat"], user["lng"], title, description,
                event_at, seats_total, price_eur,
                ingredient_weights,
                photo_url=photo_url,
            )
        st.session_state["just_published"] = True
        st.switch_page("frontend/pages/profile.py")
    except services.ServiceError as error:
        st.error(str(error))
