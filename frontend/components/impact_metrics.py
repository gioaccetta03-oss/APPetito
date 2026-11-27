# -*- coding: utf-8 -*-
import streamlit as st


def render_impact_metrics(kg_saved, kg_co2_avoided, euros_saved):
    """Three side-by-side numbers: food saved, CO2 avoided, money saved."""
    col1, col2, col3 = st.columns(3)
    col1.metric("🍲 Food saved", f"{kg_saved:.1f} kg")
    col2.metric("🌍 CO2 avoided", f"{kg_co2_avoided:.1f} kg")
    col3.metric("💶 Money saved", f"{euros_saved:.2f} EUR")
