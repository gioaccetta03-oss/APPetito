# -*- coding: utf-8 -*-
"""HTML for chat bubbles, and the chat screen's styles."""
import re
from html import escape

import streamlit as st

from backend import queries
from frontend import icons, photos, timefmt
from frontend.theme import PHONE_WIDTH, active_colors

_LINK = re.compile(r"(https://[^\s<]+)")


def _linkify(text):
    """Escape the text, then turn https addresses into links to a new tab."""
    parts = _LINK.split(str(text))
    html = ""
    for index, part in enumerate(parts):
        if index % 2:
            html += f'<a href="{escape(part)}" target="_blank" rel="noopener noreferrer">{escape(part)}</a>'
        else:
            html += escape(part)
    return html


def messages_html(messages, viewer_id, now):
    """The whole thread: day separators, my bubbles right, theirs left,
    automatic messages centred."""
    blocks = []
    last_day = None
    for message in messages:
        sent_at = queries.parse_ts(message["sent_at"])
        if sent_at.date() != last_day:
            last_day = sent_at.date()
            label = timefmt.day(sent_at.replace(hour=12), now)
            blocks.append(f'<div class="apt-day">{escape(label)}</div>')

        sender = str(message.get("sender_id") or "")
        if not sender:
            blocks.append(f'<div class="apt-system">{_linkify(message["text"])}</div>')
            continue

        side = "mine" if sender == str(viewer_id) else "theirs"
        body = ""
        if message.get("photo_url"):
            src = photos.image_src(message["photo_url"], photos.FALLBACK_POST)
            body += f'<img alt="photo" src="{escape(src)}"/>'
        if str(message.get("text") or "").strip():
            body += f"<div>{_linkify(message['text'])}</div>"
        blocks.append(
            f'<div class="apt-row {side}"><div class="apt-bubble">{body}</div>'
            f'<div class="apt-time">{sent_at.strftime("%H:%M")}</div></div>'
        )
    return f'<div class="apt-thread">{"".join(blocks)}</div>'


def chat_css():
    colors = active_colors()
    dark = st.session_state.get("dark_mode", False)
    surface = "#2b2b2b" if dark else colors["white"]
    page = "#1e1e1e" if dark else colors["cream"]
    ink = "#eaeaea" if dark else colors["dark_text"]
    muted = colors["muted_text"]
    st.markdown(f"""
    <style>
    .apt-thread {{ display: flex; flex-direction: column; gap: 0.7rem; }}
    .stApp .apt-day, .stApp .apt-system {{ text-align: center; color: {muted}; font-size: 0.78rem; }}
    .apt-system {{ padding: 0 1.5rem; }}
    .apt-row {{ display: flex; flex-direction: column; max-width: 80%; }}
    .apt-row.mine {{ align-self: flex-end; align-items: flex-end; }}
    .apt-row.theirs {{ align-self: flex-start; align-items: flex-start; }}
    .apt-bubble {{ padding: 0.65rem 0.95rem; border-radius: 20px; font-size: 0.92rem; overflow-wrap: anywhere; }}
    .apt-bubble img {{ display: block; max-width: 100%; border-radius: 12px; margin-bottom: 0.2rem; }}
    .apt-row.mine .apt-bubble {{ background: {colors['leaf']}; border-bottom-right-radius: 5px; }}
    .stApp .apt-row.mine .apt-bubble, .stApp .apt-row.mine .apt-bubble div,
    .stApp .apt-row.mine .apt-bubble a {{ color: #FFFFFF; }}
    .apt-row.theirs .apt-bubble {{ background: {surface}; border-bottom-left-radius: 5px; }}
    .stApp .apt-time {{ color: {muted}; font-size: 0.7rem; margin-top: 0.15rem; }}

    .st-key-eventcard {{
        background: {surface}; border: 2px solid {colors['pale_green']}; border-radius: 24px;
        padding: 0.9rem 1.1rem; gap: 0.55rem !important;
    }}
    .st-key-eventcard [data-testid="stMarkdownContainer"] {{ margin-bottom: 0 !important; }}
    .st-key-event_actions {{ flex-wrap: nowrap !important; }}
    .st-key-event_actions > div {{ flex: 1 1 0 !important; min-width: 0 !important; }}
    .st-key-event_actions a, .st-key-event_actions button {{
        width: 100% !important; border-radius: 14px !important; justify-content: center;
    }}
    .st-key-event_actions a {{ background: {colors['leaf']} !important; border: none !important; }}
    .stApp .st-key-event_actions a p {{ color: #FFFFFF !important; }}
    .stApp .st-key-event_actions p {{ font-size: 0.86rem !important; font-weight: 600; white-space: nowrap; }}

    /* the composer sits just above the bottom bar */
    .st-key-composer {{
        position: fixed !important; left: 50%; transform: translateX(-50%); z-index: 999;
        bottom: calc(3.1rem + env(safe-area-inset-bottom, 0px));
        width: 100% !important; max-width: {PHONE_WIDTH}; background: {page};
        padding: 0.5rem 0.9rem 0.55rem 0.9rem; gap: 0.5rem !important;
    }}
    .stApp .block-container {{ padding-bottom: 12.5rem; }}
    .st-key-quickreplies {{
        flex-wrap: nowrap !important; overflow-x: auto; scrollbar-width: none;
    }}
    .st-key-quickreplies > div {{ flex: 0 0 auto !important; width: auto !important; }}
    .st-key-quickreplies button {{
        border-radius: 999px !important; background: {surface} !important; padding: 0.3rem 0.85rem !important;
        border: 1px solid {colors['pale_green']} !important;
    }}
    .stApp .st-key-quickreplies button p {{
        color: {colors['leaf']} !important; font-weight: 600; font-size: 0.82rem !important; white-space: nowrap;
    }}
    .st-key-inputrow {{ flex-wrap: nowrap !important; align-items: center; }}
    .st-key-inputrow > div:has(> .st-key-chatinput) {{ flex: 1 1 0 !important; min-width: 0 !important; }}
    .st-key-camera [data-testid="stPopover"] button {{
        width: 2.8rem; height: 2.8rem; border-radius: 999px !important; border: none !important;
        background: {surface} !important; padding: 0 !important; position: relative;
    }}
    .st-key-camera [data-testid="stPopover"] button > * {{ display: none !important; }}
    .st-key-camera [data-testid="stPopover"] button::after {{
        content: ""; position: absolute; inset: 0; margin: auto; width: 1.35rem; height: 1.35rem;
        background: {ink};
        -webkit-mask: url("{icons.data_uri('camera')}") center / contain no-repeat;
        mask: url("{icons.data_uri('camera')}") center / contain no-repeat;
    }}
    .st-key-chatinput [data-testid="stChatInput"] > div {{ border-radius: 999px !important; background: {surface}; }}
    .st-key-chatinput [data-testid="stChatInputSubmitButton"] {{
        background: {colors['leaf']} !important; border-radius: 999px !important;
    }}
    .st-key-chatinput [data-testid="stChatInputSubmitButton"] svg {{ fill: #FFFFFF; color: #FFFFFF; }}

    /* chat header: other person's name and role in the title slot */
    .st-key-chatwho {{ gap: 0 !important; }}
    .st-key-chatwho [data-testid="stMarkdownContainer"] {{ margin-bottom: 0 !important; }}
    .stApp .st-key-appheader .st-key-chatwho button {{
        border: none !important; background: transparent !important; box-shadow: none !important;
        width: auto !important; height: auto !important; min-height: 0 !important; padding: 0 !important;
        border-radius: 0 !important; white-space: nowrap;
    }}
    .stApp .st-key-appheader .st-key-chatwho button p {{ font-weight: 700; font-size: 1.05rem !important; }}
    </style>
    """, unsafe_allow_html=True)
