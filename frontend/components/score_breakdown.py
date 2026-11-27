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
    """The 'why this match?' panel: overall score plus each weighted component."""
    st.markdown(f"**Why this match? {score:.0f}%**")
    for key, weight in WEIGHTS.items():
        value = min(max(components.get(key, 0.0), 0.0), 1.0)
        st.caption(f"{COMPONENT_LABEL[key]} (weight {weight:.0%})")
        st.progress(value)
