# -*- coding: utf-8 -*-
"""Building blocks shared by "Host a meal" and "Give away food"."""
import base64
from html import escape

import streamlit as st

from backend import db
from backend import photos as photo_storage
from backend import scoring
from backend.models import INGREDIENTS
from frontend import icons
from frontend.i18n import t
from frontend.theme import active_colors

COMMON_SUGGESTIONS = ["Garlic", "Onion", "Eggs", "Butter", "Chili", "Tomato", "Basil", "Olive Oil"]
MAX_SUGGESTIONS = 5
MAX_PHOTOS = 4


def form_css():
    colors = active_colors()
    dark = st.session_state.get("dark_mode", False)
    surface = "#2b2b2b" if dark else colors["white"]
    st.markdown(f"""
    <style>
    .stApp .apt-label {{ font-weight: 700; font-size: 0.95rem; margin-top: 0.4rem; }}
    .stApp .apt-help {{ color: {colors['muted_text']}; font-size: 0.8rem; }}
    .stApp [data-testid="stTextInputRootElement"], .stApp [data-testid="stTextArea"] textarea,
    .stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div, .stApp [data-testid="stDateInput"] > div > div,
    .stApp [data-testid="stTimeInput"] > div > div {{
        border-radius: 16px !important; background: {surface} !important;
    }}
    .stApp [data-testid="stMultiSelect"] span[data-tag] {{
        background: {colors['tomato']} !important; border-radius: 999px !important;
    }}
    .stApp [data-testid="stMultiSelect"] span[data-tag] * {{ color: #FFFFFF !important; fill: #FFFFFF; }}
    .st-key-suggestions {{ gap: 0.4rem !important; }}
    .st-key-suggestions button {{
        border: 1px dashed rgba(122,106,98,0.55) !important; border-radius: 999px !important;
        background: {surface} !important; padding: 0.2rem 0.75rem !important; min-height: 2.1rem;
    }}
    .stApp .st-key-suggestions button p {{ font-size: 0.82rem !important; font-weight: 600; }}
    .apt-allergen {{ background: {colors['pale_red']}; border-radius: 16px; padding: 0.6rem 0.9rem; font-size: 0.83rem; }}
    .stApp .apt-allergen {{ color: {colors['muted_text']}; }}
    .st-key-offer_photos [data-testid="stFileUploaderDropzone"] {{
        border: 2px dashed {colors['tomato']} !important; background: {colors['pale_red']} !important; border-radius: 20px;
    }}
    .apt-thumbs {{ display: flex; gap: 0.5rem; flex-wrap: wrap; }}
    .apt-thumbs img {{ width: 5.2rem; height: 5.2rem; object-fit: cover; border-radius: 18px; }}
    .st-key-seats {{
        flex-wrap: nowrap !important; background: {surface}; border-radius: 18px; padding: 0.6rem 0.7rem 0.6rem 1rem;
    }}
    .st-key-seats > div:first-child {{ flex: 1 1 0 !important; }}
    .st-key-seats > div:not(:first-child) {{ flex: 0 0 auto !important; width: auto !important; }}
    .st-key-seats button {{ width: 2.6rem; height: 2.6rem; border-radius: 999px !important; border: none !important; padding: 0 !important; }}
    .st-key-seats_minus button {{ background: {colors['pale_red']} !important; }}
    .st-key-seats_plus button {{ background: {colors['tomato']} !important; }}
    .stApp .st-key-seats_minus button p {{ color: {colors['tomato']}; font-size: 1.3rem !important; font-weight: 700; }}
    .stApp .st-key-seats_plus button p {{ color: #FFFFFF; font-size: 1.3rem !important; font-weight: 700; }}
    .st-key-submit_offer button {{
        background: {colors['tomato']} !important; border: none !important; border-radius: 18px !important; min-height: 3.3rem;
    }}
    .stApp .st-key-submit_offer button p {{ color: #FFFFFF !important; font-weight: 700; font-size: 1.05rem !important; }}
    </style>
    """, unsafe_allow_html=True)


def label(key):
    st.markdown(f'<div class="apt-label">{escape(t(key))}</div>', unsafe_allow_html=True)


def help_text(key):
    st.markdown(f'<div class="apt-help">{escape(t(key))}</div>', unsafe_allow_html=True)


def _add_ingredient(state_key, name):
    st.session_state[state_key] = st.session_state.get(state_key, []) + [name]


def ingredient_picker(state_key):
    """Search box with removable chips, plus one-tap suggestions.
    Returns the chosen ingredient rows."""
    by_name = {row["name"]: row for row in db.get(INGREDIENTS)}
    st.session_state.setdefault(state_key, [])
    chosen = st.multiselect(t("search_ingredients"), sorted(by_name), key=state_key,
                            placeholder=t("search_ingredients"), label_visibility="collapsed")
    suggestions = [name for name in COMMON_SUGGESTIONS if name in by_name and name not in chosen]
    if suggestions:
        help_text("suggestions")
        with st.container(key="suggestions", horizontal=True):
            for name in suggestions[:MAX_SUGGESTIONS]:
                st.button(f"＋ {name}", key=f"suggest_{name}", on_click=_add_ingredient,
                          args=(state_key, name))
    return [by_name[name] for name in chosen]


def allergen_message(ingredients):
    """"Contains gluten and lactose: guests with allergies will see it." """
    found = [t(f"allergen_{name}") for name in scoring.dish_allergens(ingredients)]
    if not found:
        return t("allergen_none")
    text = found[0] if len(found) == 1 else f"{', '.join(found[:-1])} {t('and_word')} {found[-1]}"
    return t("allergen_notice", items=text)


def allergen_notice(ingredients):
    if ingredients:
        st.markdown(f'<div class="apt-allergen">{escape(allergen_message(ingredients))}</div>',
                    unsafe_allow_html=True)


def photo_picker(key):
    label("photos_label")
    with st.container(key="offer_photos"):
        uploads = st.file_uploader(t("add_photo"), type=["jpg", "jpeg", "png"], accept_multiple_files=True,
                                   key=key, label_visibility="collapsed") or []
    uploads = uploads[:MAX_PHOTOS]
    if uploads:
        images = "".join(
            f'<img alt="" src="data:{upload.type};base64,{base64.b64encode(upload.getvalue()).decode("ascii")}"/>'
            for upload in uploads
        )
        st.markdown(f'<div class="apt-thumbs">{images}</div>', unsafe_allow_html=True)
    return uploads


def save_photos(uploads, user_id):
    return [photo_storage.save_photo(upload, prefix=f"post_{user_id}_{index}")
            for index, upload in enumerate(uploads)]


def clear_form(prefix):
    """Forget what was typed, once it has been published."""
    for key in [k for k in st.session_state if str(k).startswith(prefix)]:
        del st.session_state[key]


def day_icon(name):
    return icons.icon(name, size=16)
