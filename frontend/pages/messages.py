# -*- coding: utf-8 -*-
"""Messages: placeholder until the request -> chat flow lands (next step)."""
import streamlit as st

from frontend import session

session.require_login()

st.title("💬 Messages")
st.info(
    "Chat is coming soon! Once you request a food item or a seat at a meal, "
    "you'll be able to talk with the other student right here."
)
