# -*- coding: utf-8 -*-
"""Messages: every conversation you're part of, split into Today / Earlier."""
from datetime import datetime
from html import escape

import streamlit as st

from backend import queries
from frontend import session, timefmt
from frontend.components.avatar import avatar_html
from frontend.components.header import header
from frontend.i18n import t
from frontend.theme import active_colors

session.require_login()
user = session.get_current_user()
header(t("nav_messages"), user=user, size="1.9rem")

now = datetime.now()
colors = active_colors()
dark = st.session_state.get("dark_mode", False)
surface = "#2b2b2b" if dark else colors["white"]

st.markdown(f"""
<style>
.st-key-msgpills [role="radiogroup"] {{ flex-wrap: nowrap !important; gap: 0.4rem !important; }}
.st-key-msgpills button {{
    border-radius: 999px !important; background: {surface} !important; padding: 0.35rem 0.95rem !important;
    border: 1px solid rgba(43,32,28,0.12) !important;
}}
.stApp .st-key-msgpills button p {{ font-weight: 600; font-size: 0.85rem !important; }}
.stApp .st-key-msgpills button[aria-checked="true"] {{ background: {colors['dark_text']} !important; }}
.stApp .st-key-msgpills button[aria-checked="true"] p {{ color: #FFFFFF !important; }}

[class*="st-key-msgrow_"] {{
    position: relative; background: {surface}; border-radius: 20px; padding: 0.8rem 0.9rem; gap: 0 !important;
}}
[class*="st-key-msgrow_"] [data-testid="stMarkdownContainer"] {{ margin-bottom: 0 !important; }}
/* invisible buttons over the row: the whole row opens the chat, the avatar the profile */
[class*="st-key-msgrow_"] > div:has(> [class*="st-key-msgopen_"]),
[class*="st-key-msgrow_"] > div:has(> [class*="st-key-msgwho_"]) {{ position: absolute !important; }}
[class*="st-key-msgrow_"] > div:has(> [class*="st-key-msgopen_"]) {{ inset: 0; z-index: 2; }}
[class*="st-key-msgrow_"] > div:has(> [class*="st-key-msgwho_"]) {{
    left: 0.9rem; top: 50%; transform: translateY(-50%); width: 3.4rem !important; height: 3.4rem; z-index: 3;
}}
[class*="st-key-msgopen_"], [class*="st-key-msgwho_"] {{ width: 100% !important; height: 100% !important; }}
[class*="st-key-msgopen_"] div, [class*="st-key-msgopen_"] button,
[class*="st-key-msgwho_"] div, [class*="st-key-msgwho_"] button {{
    width: 100% !important; height: 100% !important; min-height: 0 !important;
}}
[class*="st-key-msgopen_"] button, [class*="st-key-msgwho_"] button {{ opacity: 0; cursor: pointer; }}
[class*="st-key-msgopen_"] button:focus-visible, [class*="st-key-msgwho_"] button:focus-visible {{ opacity: 0.25; }}

.apt-msg {{ display: flex; gap: 0.8rem; align-items: center; }}
.apt-msg-main {{ flex: 1 1 0; min-width: 0; }}
.apt-msg-line {{ white-space: nowrap; overflow: hidden; text-overflow: ellipsis; font-size: 0.82rem; }}
.stApp .apt-msg-muted {{ color: {colors['muted_text']}; }}
.apt-msg-line.unread {{ font-weight: 700; }}
.apt-msg-name {{ font-weight: 700; font-size: 0.98rem; margin-right: 0.4rem; }}
.apt-kind {{ border-radius: 999px; padding: 0.05rem 0.55rem; font-size: 0.7rem; font-weight: 700; }}
.stApp .apt-kind.meal {{ background: {colors['pale_green']}; color: {colors['leaf']}; }}
.stApp .apt-kind.food {{ background: {colors['pale_red']}; color: {colors['tomato']}; }}
.apt-msg-side {{
    display: flex; flex-direction: column; align-items: flex-end; gap: 0.5rem;
    font-size: 0.74rem; color: {colors['muted_text']};
}}
.apt-dot {{ width: 0.65rem; height: 0.65rem; border-radius: 50%; background: {colors['leaf']}; }}
.stApp .apt-section {{
    font-size: 0.76rem; font-weight: 700; letter-spacing: 0.06em; color: {colors['muted_text']};
}}
</style>
""", unsafe_allow_html=True)

with st.container(key="msgpills"):
    chosen = st.pills("filter", ["all", "meal", "food"], default="all", key="messages_filter",
                      format_func=lambda value: t(f"msg_filter_{value}"),
                      label_visibility="collapsed") or "all"

items = [item for item in queries.get_inbox(user["id"])
         if chosen == "all" or (item["post"] and item["post"]["kind"] == chosen)]

if not items:
    st.info(t("empty_messages"))


def _subtitle(post):
    if post is None:
        return t("direct_chat")
    if post["kind"] == "meal":
        return f"{post['title']} · {timefmt.day_time(post['event_at'], now)}"
    deadline = queries.parse_ts(post.get("pickup_end") or post["expiry_at"])
    return f"{post['title']} · {timefmt.pickup_by(deadline, now)}"


def _row(item):
    conversation = item["conversation"]
    other = item["other"]
    post = item["post"]
    unread = item["unread"]
    last = item["last_message"]
    preview = ""
    if last:
        preview = str(last.get("text") or "").strip() or t("photo_message")

    tag = ""
    if post is not None:
        label = t("tag_pickup") if post["kind"] == "food" else t(queries.meal_type(post))
        tag = f'<span class="apt-kind {post["kind"]}">{escape(label)}</span>'
    dot = f'<span class="apt-dot" role="img" aria-label="{escape(t("unread"))}"></span>' if unread else ""
    weight = "unread" if unread else "apt-msg-muted"

    with st.container(key=f"msgrow_{conversation['id']}"):
        st.markdown(
            f'<div class="apt-msg">{avatar_html(other, size=54)}'
            f'<div class="apt-msg-main"><div><span class="apt-msg-name">{escape(other["name"].split()[0])}</span>{tag}</div>'
            f'<div class="apt-msg-line apt-msg-muted">{escape(_subtitle(post))}</div>'
            f'<div class="apt-msg-line {weight}">{escape(preview)}</div></div>'
            f'<div class="apt-msg-side"><span>{escape(timefmt.short_ago(item["last_at"], now))}</span>{dot}</div></div>',
            unsafe_allow_html=True,
        )
        with st.container(key=f"msgopen_{conversation['id']}"):
            if st.button(t("open_chat"), key=f"open_{conversation['id']}"):
                st.session_state["selected_conversation_id"] = conversation["id"]
                st.switch_page("frontend/pages/conversation.py")
        with st.container(key=f"msgwho_{conversation['id']}"):
            if st.button(other["name"], key=f"user_link_conv_{conversation['id']}_{other['id']}"):
                st.session_state["viewed_user_id"] = other["id"]
                st.switch_page("frontend/pages/public_profile.py")


for section, wanted_today in (("section_today", True), ("section_earlier", False)):
    section_items = [item for item in items if (item["last_at"].date() >= now.date()) == wanted_today]
    if section_items:
        st.markdown(f'<div class="apt-section">{escape(t(section).upper())}</div>', unsafe_allow_html=True)
        for item in section_items:
            _row(item)
