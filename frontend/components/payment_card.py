# -*- coding: utf-8 -*-
"""The payment card pinned in a chat once a request is accepted.

The payment is SIMULATED: no money moves, and no card or bank details are asked
for. A free offer gets a single line instead of a card with controls.
"""
from html import escape

import streamlit as st

from backend import queries, services
from backend.models import MATCH_ACCEPTED, MATCH_DONE, PAY_CASH, PAYMENT_METHODS
from frontend import timefmt
from frontend.i18n import t
from frontend.theme import FONT_DISPLAY, active_colors


def method_label(method, kind):
    if method == PAY_CASH:
        return t("pay_cash_meal" if kind == "meal" else "pay_cash_food")
    return t(f"pay_{method}")


def _css(accent, pale):
    colors = active_colors()
    dark = st.session_state.get("dark_mode", False)
    surface = "#2b2b2b" if dark else colors["white"]
    st.markdown(f"""<style>
    .st-key-paymentcard {{
        background: {surface}; border: 2px solid {pale}; border-radius: 24px;
        padding: 0.8rem 1.1rem; gap: 0.45rem !important;
    }}
    .st-key-paymentcard [data-testid="stMarkdownContainer"] {{ margin-bottom: 0 !important; }}
    .apt-pay-head {{ display: flex; justify-content: space-between; align-items: baseline; gap: 0.6rem; }}
    .stApp .apt-pay-title.apt-pay-title {{ font-family: {FONT_DISPLAY}; font-weight: 700; font-size: 1.05rem; }}
    .apt-pay-amount {{ font-weight: 700; }}
    .stApp .apt-pay-note {{ color: {colors['muted_text']}; font-size: 0.74rem; }}
    .st-key-pay_cta button {{ background: {accent} !important; border: none !important; border-radius: 14px !important; }}
    .stApp .st-key-pay_cta button p {{ color: #FFFFFF !important; font-weight: 700; }}
    </style>""", unsafe_allow_html=True)


def _line(text, css_class=""):
    st.markdown(f'<div class="{css_class}" style="font-size:0.86rem;">{escape(text)}</div>',
                unsafe_allow_html=True)


def payment_card(match, post, user, now):
    """Nothing while the request is pending, declined or expired."""
    if match["status"] not in (MATCH_ACCEPTED, MATCH_DONE):
        return
    colors = active_colors()
    kind = post["kind"]
    _css(colors["leaf"] if kind == "meal" else colors["tomato"],
         colors["pale_green"] if kind == "meal" else colors["pale_red"])

    price = queries.post_price(post)
    with st.container(key="paymentcard"):
        if price <= 0:
            _line(t("pay_free"))
            return

        amount = f"€{price:.2f}"
        amount_text = t("pay_per_seat", amount=amount) if kind == "meal" else amount
        st.markdown(
            f'<div class="apt-pay-head"><span class="apt-pay-title">{escape(t("pay_title"))}</span>'
            f'<span class="apt-pay-amount">{escape(amount_text)}</span></div>',
            unsafe_allow_html=True,
        )
        method = match.get("payment_method")
        payer = queries.get_user(match["requester_id"])["name"].split()[0]
        is_payer = str(match["requester_id"]) == str(user["id"])

        if queries.is_paid(match):
            paid_at = queries.parse_ts(match["paid_at"])
            _line(t("pay_paid", method=method_label(method, kind), time=timefmt.day_time(paid_at, now)))
        elif not is_payer:
            if method in PAYMENT_METHODS:
                _line(t("pay_chosen", name=payer, method=method_label(method, kind)))
            else:
                _line(t("pay_waiting_choice", name=payer))
            _line(f"⏳ {t('pay_pending')}")
        else:
            _payer_controls(match, user, kind, amount, payer, method, now)
        st.markdown(f'<div class="apt-pay-note">{escape(t("pay_demo_note"))}</div>', unsafe_allow_html=True)


def _payer_controls(match, user, kind, amount, payer, method, now):
    key = f"pay_method_{match['id']}"
    chosen = st.radio(
        t("pay_choose"), PAYMENT_METHODS, key=key,
        index=PAYMENT_METHODS.index(method) if method in PAYMENT_METHODS else None,
        format_func=lambda value: method_label(value, kind),
    )
    if chosen and chosen != method:
        services.choose_payment_method(match["id"], user["id"], chosen)
        method = chosen
    label = t("pay_mark_paid" if method == PAY_CASH else "pay_now_demo")
    with st.container(key="pay_cta"):
        if st.button(label, key="pay_btn", disabled=not method, width="stretch"):
            try:
                services.mark_paid(match["id"], user["id"], now=now,
                                   message=t(f"pay_msg_{method}", name=payer, amount=amount))
            except services.ServiceError as error:
                st.error(str(error))
            else:
                st.rerun()
