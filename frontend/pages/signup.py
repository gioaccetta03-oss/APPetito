# -*- coding: utf-8 -*-
"""Student identification: a screenshot/demo-only screen reachable from the
login screen's "Sign up" button.

Nothing here is real: the university/email/code/upload are never checked,
sent, or written anywhere -- it only flips a couple of session_state flags
so the screen can show its own "sent"/"verified" states. No backend call,
no database write. Do not wire this up to anything real without replacing
every piece of it.
"""
from html import escape

import streamlit as st

from frontend.components.header import header
from frontend.i18n import t
from frontend.theme import FONT_DISPLAY, active_colors

colors = active_colors()
dark = st.session_state.get("dark_mode", False)
surface = "#2b2b2b" if dark else colors["white"]
ink = "#eaeaea" if dark else colors["dark_text"]
muted = colors["muted_text"]

st.markdown(f"""
<style>
.stApp .apt-signup-subtitle.apt-signup-subtitle {{
    font-family: {FONT_DISPLAY}; font-weight: 700; font-size: 1.15rem; margin: 0.2rem 0 1rem 0;
}}
.st-key-signup_card {{
    background: {surface}; border-radius: 24px; padding: 1.1rem 1.1rem; gap: 0.8rem !important;
    box-shadow: 0 2px 12px rgba(43,32,28,0.08);
}}
.apt-signup-hint {{ font-size: 0.76rem; color: {muted}; margin-top: -0.4rem; }}
.st-key-send_code_btn button, .st-key-verify_btn button, .st-key-continue_btn button {{
    min-height: 2.9rem; border-radius: 14px !important; border: none !important;
}}
.stApp .st-key-send_code_btn button, .stApp .st-key-verify_btn button, .stApp .st-key-continue_btn button {{
    background: {colors['leaf']} !important;
}}
.stApp .st-key-send_code_btn button p, .stApp .st-key-verify_btn button p, .stApp .st-key-continue_btn button p {{
    color: #FFFFFF !important; font-weight: 700;
}}
.apt-verified-badge {{
    display: inline-flex; align-items: center; gap: 0.4rem; background: {colors['pale_green']};
    color: {colors['leaf']}; border-radius: 999px; padding: 0.45rem 1rem; font-weight: 700; font-size: 0.95rem;
}}
.apt-signup-privacy {{ font-size: 0.78rem; color: {muted}; text-align: center; margin-top: 0.6rem; }}
</style>
""", unsafe_allow_html=True)

header(t("signup_title"), back_to="frontend/pages/home.py", show_avatar=False)
st.markdown(f'<div class="apt-signup-subtitle">{escape(t("signup_subtitle"))}</div>', unsafe_allow_html=True)

with st.container(key="signup_card"):
    universities = ["ENSAI", "Université de Rennes", "Sciences Po Rennes", t("university_other")]
    st.selectbox(t("university_label"), universities, key="signup_university")

    st.text_input(t("uni_email_label"), key="signup_email", placeholder=t("uni_email_hint"))
    st.markdown(f'<div class="apt-signup-hint">{escape(t("uni_email_hint"))}</div>', unsafe_allow_html=True)

    card_photo = st.file_uploader(t("student_card_label"), type=["jpg", "jpeg", "png"], key="signup_card_photo")
    st.markdown(f'<div class="apt-signup-hint">{escape(t("student_card_help"))}</div>', unsafe_allow_html=True)
    if card_photo is not None:
        st.success(t("student_card_uploaded", name=card_photo.name))

    code_sent = st.session_state.get("signup_code_sent", False)
    verified = st.session_state.get("signup_verified", False)

    if not code_sent:
        with st.container(key="send_code_btn"):
            if st.button(t("send_code_button"), key="send_code", width="stretch"):
                st.session_state["signup_code_sent"] = True
                st.rerun()
    else:
        email = st.session_state.get("signup_email") or t("uni_email_hint")
        st.info(t("code_sent_to", email=email))
        if not verified:
            st.text_input(t("code_input_label"), key="signup_code", max_chars=6, placeholder="123456")
            with st.container(key="verify_btn"):
                if st.button(t("verify_button"), key="verify_code", width="stretch"):
                    st.session_state["signup_verified"] = True
                    st.rerun()
        else:
            st.markdown(f'<div class="apt-verified-badge">{escape(t("student_verified"))}</div>',
                        unsafe_allow_html=True)
            with st.container(key="continue_btn"):
                if st.button(t("continue_to_app"), key="continue_app", width="stretch"):
                    st.switch_page("frontend/pages/home.py")

st.markdown(f'<div class="apt-signup-privacy">{escape(t("signup_privacy_note"))}</div>', unsafe_allow_html=True)
