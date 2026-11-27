# -*- coding: utf-8 -*-
import streamlit as st

from backend.scoring import WEIGHTS

COMPONENT_LABEL = {
    "distance": "Distance",
    "interests": "Shared interests",
    "language": "Shared language",
    "rating": "Owner rating",
    "timing": "Timing",
}


def render_score_breakdown(score, components):
    """The 'why this match?' panel: overall score, then each component with
    its weight and exactly how many of the final points it contributed --
    e.g. "Distance (weight 25%): 21.4 pts" -- so any score can be explained
    live, point by point."""
    st.markdown(f"**Why this match? {score:.0f}%**")
    for key, weight in WEIGHTS.items():
        value = min(max(components.get(key, 0.0), 0.0), 1.0)
        points = weight * value * 100
        st.caption(f"{COMPONENT_LABEL[key]} (weight {weight:.0%}): {points:.1f} pts")
        st.progress(value)
