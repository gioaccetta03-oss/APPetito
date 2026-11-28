# -*- coding: utf-8 -*-
from html import escape

import streamlit as st

from backend.scoring import weights_for
from frontend.i18n import t


def render_score_breakdown(score, components, kind):
    """The 'why this match?' panel: overall score, then each component with
    its weight and exactly how many of the final points it contributed --
    e.g. "Distance (weight 25%): 21.4 pts" -- so any score can be explained
    live, point by point."""
    rows = ""
    for key, weight in weights_for(kind).items():
        value = min(max(components.get(key, 0.0), 0.0), 1.0)
        text = t("score_line", label=t(f"score_{key}"), weight=f"{weight:.0%}",
                 points=f"{weight * value * 100:.1f}")
        rows += (
            f'<div style="margin-top:0.55rem;font-size:0.82rem;">{escape(text)}</div>'
            f'<div class="apt-scorebar"><div style="width:{value * 100:.0f}%"></div></div>'
        )
    st.markdown(
        f'<div><div class="apt-detail-heading">{escape(t("why_match", score=f"{score:.0f}"))}</div>{rows}</div>',
        unsafe_allow_html=True,
    )
