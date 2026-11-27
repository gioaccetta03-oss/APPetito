# -*- coding: utf-8 -*-
"""Formats a distance for display -- exact, or a privacy-preserving bucket
when Settings -> Privacy -> "show approximate distance only" is on
(the default)."""
import streamlit as st


def format_distance(distance_km):
    if not st.session_state.get("privacy_approx_distance", True):
        return f"{distance_km:.1f} km"
    if distance_km < 1:
        return "< 1 km"
    if distance_km < 3:
        return "1-3 km"
    if distance_km < 5:
        return "3-5 km"
    if distance_km < 10:
        return "5-10 km"
    return "10+ km"
