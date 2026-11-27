# -*- coding: utf-8 -*-
import streamlit as st

from backend.scoring import dish_diets
from frontend import style


def render_diet_badges(ingredients):
    """Show which diets a dish (its list of ingredient rows) is compatible with."""
    diets = dish_diets(ingredients or [])
    compatible = [key for key, ok in diets.items() if ok]
    if not compatible:
        st.caption("No diet info yet")
        return
    st.caption(" ".join(f"{style.DIET_EMOJI[key]} {style.DIET_LABEL[key]}" for key in compatible))
