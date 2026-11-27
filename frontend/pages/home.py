# -*- coding: utf-8 -*-
"""Home: the first page -- logo, tagline and the login form (mockup 00).

There is one demo account and no real verification yet: "Log in" always signs
that account in. Both boxes come pre-filled with that account's e-mail and a
made-up password; their values are never read, checked or stored. A real student-e-mail check can be
plugged into session.log_in() later without touching any other page. "Forgot
password?" and "Sign up" just say they aren't available in the demo.
"""
from html import escape

import streamlit as st

from backend import queries
from frontend import session
from frontend.i18n import t
from frontend.icons import tomato_icon
from frontend.theme import FONT_DISPLAY, active_colors

if session.get_current_user_id() is not None:
    st.switch_page("frontend/pages/welcome.py")

colors = active_colors()
dark = st.session_state.get("dark_mode", False)
page = "#1e1e1e" if dark else colors["white"]
ink = "#eaeaea" if dark else colors["dark_text"]
line = "#E3D5C8"

st.markdown(f"""
<style>
.stApp {{ background: {page} !important; }}
.stApp .block-container {{ padding: 0.75rem 1.5rem 1rem 1.5rem; }}
.st-key-login {{ gap: 0.8rem !important; }}
/* little space above the logo; the gap below it and the logo itself shrink on
   short windows, so the whole page fits without scrolling like the others */
.apt-brand {{
    text-align: center;
    padding: clamp(0.25rem, 3vh, 1.5rem) 0 clamp(0.75rem, calc((100vh - 620px) * 0.4), 4.5rem) 0;
}}
.apt-brand svg {{ width: auto; height: clamp(5rem, 15vh, 8.1rem); }}
.stApp .apt-wordmark.apt-wordmark {{
    font-family: {FONT_DISPLAY}; font-weight: 700; font-size: 3.47rem; line-height: 1.1; color: {ink};
    margin: 0.85rem 0 0.2rem 0;
}}
.stApp .apt-slogan.apt-slogan {{ font-family: {FONT_DISPLAY}; font-weight: 700; font-size: 1.2rem; line-height: 1.35; }}
.stApp .apt-slogan.first {{ color: {colors['tomato']}; }}
.stApp .apt-slogan.second {{ color: {colors['leaf']}; }}

.st-key-login [data-testid="stTextInputRootElement"] {{
    height: 3.35rem; border-radius: 16px !important; border: 1px solid {line} !important;
    background: {page} !important; padding-left: 0.5rem;
}}
.st-key-login [data-testid="stTextInputRootElement"] * {{ background: transparent !important; }}
.st-key-login input {{ font-size: 0.98rem !important; }}
.st-key-login [data-testid="InputInstructions"] {{ display: none; }}

.st-key-login [data-testid="stTextInput"] button {{ display: none; }}
.st-key-forgot {{ align-items: flex-end !important; margin: -0.3rem 0 -0.35rem 0; }}
.st-key-forgot [data-testid="stElementContainer"] {{ width: auto !important; }}
.st-key-forgot button {{ background: transparent !important; border: none !important; padding: 0 !important; min-height: 0 !important; }}
.stApp .st-key-forgot button p {{
    color: {colors['leaf']} !important; font-weight: 700; font-size: 0.85rem !important; text-decoration: underline;
}}
.st-key-login_cta button, .st-key-signup button {{ min-height: 3.35rem; border-radius: 16px !important; }}
.stApp .st-key-login_cta button {{ background: {colors['leaf']} !important; border: none !important; }}
.stApp .st-key-login_cta button p {{ color: #FFFFFF !important; }}
.st-key-signup button {{ background: {page} !important; border: 2px solid {line} !important; }}
.stApp .st-key-login_cta button p, .stApp .st-key-signup button p {{ font-weight: 700; font-size: 1.02rem !important; }}
.apt-divider {{ display: flex; align-items: center; gap: 0.75rem; }}
.apt-divider::before, .apt-divider::after {{ content: ""; flex: 1; height: 1px; background: {line}; }}
.stApp .apt-divider span {{ color: {colors['muted_text']}; font-size: 0.85rem; white-space: nowrap; }}
</style>
""", unsafe_allow_html=True)

# the tagline is two lines in two colours, split at its comma
first, _comma, second = t("logo_tagline").partition(",")

with st.container(key="login"):
    st.markdown(
        f'<div class="apt-brand">{tomato_icon(size=130, body=colors["tomato"], leaf=colors["leaf"])}'
        f'<div class="apt-wordmark">{escape(t("app_name").lower())}</div>'
        f'<div class="apt-slogan first">{escape(first)},</div>'
        f'<div class="apt-slogan second">{escape(second.strip())}</div></div>',
        unsafe_allow_html=True,
    )

    demo_user = queries.get_user(session.DEMO_USER_ID) or {}
    st.text_input(t("login_email_label"), value=demo_user.get("email", ""), key="login_email",
                  placeholder=t("login_email_placeholder"),
                  label_visibility="collapsed", autocomplete="off")
    # "new-password" stops browsers filling in a real saved password here
    st.text_input(t("password"), value=session.DEMO_LOGIN_PASSWORD, key="login_password",
                  type="password", placeholder=t("password"),
                  label_visibility="collapsed", autocomplete="new-password")

    with st.container(key="forgot"):
        forgot = st.button(t("forgot_password"), key="forgot_btn", type="tertiary")
    if forgot:
        st.info(t("demo_no_password_reset"))

    with st.container(key="login_cta"):
        if st.button(t("login_button"), key="login_btn", width="stretch"):
            session.log_in()
            st.switch_page("frontend/pages/welcome.py")

    st.markdown(f'<div class="apt-divider"><span>{escape(t("new_here"))}</span></div>', unsafe_allow_html=True)

    with st.container(key="signup"):
        signup = st.button(t("sign_up"), key="signup_btn", width="stretch")
    if signup:
        st.info(t("demo_no_signup"))
