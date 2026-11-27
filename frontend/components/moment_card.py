# -*- coding: utf-8 -*-
"""A "Moment": somebody's review of a past meal or pick-up, shown in the Feed."""
from html import escape

import streamlit as st

from backend import queries, services
from frontend import icons, photos, timefmt
from frontend.components.avatar import avatar_html
from frontend.components.stars import stars_html
from frontend.i18n import t
from frontend.theme import active_colors


def moment_css():
    colors = active_colors()
    dark = st.session_state.get("dark_mode", False)
    surface = "#2b2b2b" if dark else colors["white"]
    ink = "#eaeaea" if dark else colors["dark_text"]
    st.markdown(f"""
    <style>
    [class*="st-key-moment_"] {{
        background: {surface}; border-radius: 24px; padding: 1rem 1.1rem 0.6rem 1.1rem;
        box-shadow: 0 2px 12px rgba(43,32,28,0.08); gap: 0.55rem !important;
    }}
    [class*="st-key-moment_"] [data-testid="stMarkdownContainer"] {{ margin-bottom: 0 !important; }}
    [class*="st-key-momenthead_"] {{ flex-wrap: nowrap !important; }}
    [class*="st-key-momenthead_"] > div:first-child {{ flex: 0 0 auto !important; width: auto !important; }}
    [class*="st-key-momenthead_"] > div:last-child {{ flex: 1 1 0 !important; min-width: 0 !important; }}
    [class*="st-key-momenthead_"] button > div, [class*="st-key-momenthead_"] button span,
    [class*="st-key-momenthead_"] button [data-testid="stMarkdownContainer"] {{
        justify-content: flex-start !important; text-align: left !important; width: 100%;
    }}
    [class*="st-key-momenthead_"] button p {{ white-space: normal !important; line-height: 1.3; }}
    [class*="st-key-momenthead_"] button {{
        white-space: normal !important; height: auto !important;
        border: none !important; background: transparent !important; padding: 0 !important;
        min-height: 0 !important; justify-content: flex-start !important; text-align: left;
    }}
    .stApp [class*="st-key-momenthead_"] button p {{ font-weight: 600; font-size: 0.9rem !important; text-align: left; }}
    .apt-grid {{ display: grid; gap: 0.5rem; height: 11rem; grid-template-columns: 2fr 1fr; grid-template-rows: 1fr 1fr; }}
    .apt-grid img {{ width: 100%; height: 100%; object-fit: cover; border-radius: 14px; min-height: 0; }}
    .apt-grid img:first-child {{ grid-row: span 2; }}
    .apt-grid.n1 {{ grid-template-columns: 1fr; }}
    .apt-grid.n2 img:nth-child(2) {{ grid-row: span 2; }}
    [class*="st-key-momentfoot_"] button {{
        border: none !important; background: transparent !important; box-shadow: none !important;
        padding: 0.2rem 0.5rem !important;
    }}
    .stApp [class*="st-key-like_"] button p {{ font-size: 1.15rem !important; }}
    .stApp [class*="st-key-like_on_"] button p {{ color: {colors['tomato']} !important; font-weight: 700; }}
    [class*="st-key-comment_"] button p {{ font-size: 0 !important; }}
    [class*="st-key-comment_"] button::after {{
        content: ""; display: inline-block; flex: 0 0 1.5rem; width: 1.5rem; height: 1.5rem; background: {ink};
        -webkit-mask: url("{icons.data_uri('message')}") center / contain no-repeat;
        mask: url("{icons.data_uri('message')}") center / contain no-repeat;
    }}
    </style>
    """, unsafe_allow_html=True)


def moment_card(user, moment, now):
    review = moment["review"]
    reviewer = moment["reviewer"]
    review_id = review["id"]
    title = t("moment_title", reviewer=reviewer["name"].split()[0], title=moment["post"]["title"],
              host=(moment["host"] or {}).get("name", "?").split()[0])

    with st.container(key=f"moment_{review_id}"):
        with st.container(key=f"momenthead_{review_id}", horizontal=True,
                          vertical_alignment="center", gap="small"):
            st.markdown(avatar_html(reviewer, size=40), unsafe_allow_html=True, width="content")
            if st.button(title, key=f"user_link_moment_{review_id}_{reviewer['id']}"):
                st.session_state["viewed_user_id"] = reviewer["id"]
                st.switch_page("frontend/pages/public_profile.py")
        st.markdown(
            f'<div class="apt-muted">{escape(t("moment_meta", when=timefmt.ago(moment["created_at"], now)))}</div>',
            unsafe_allow_html=True,
        )

        urls = moment["photos"][:3]
        if urls:
            images = "".join(
                f'<img alt="" src="{escape(photos.image_src(url, photos.FALLBACK_POST))}"/>' for url in urls
            )
            st.markdown(f'<div class="apt-grid n{len(urls)}">{images}</div>', unsafe_allow_html=True)

        st.markdown(
            f'<div>{stars_html(review["rating"], size=17)}</div>'
            f'<div style="margin-top:0.35rem;">{escape(str(review.get("comment") or ""))}</div>',
            unsafe_allow_html=True,
        )

        with st.container(key=f"momentfoot_{review_id}", horizontal=True,
                          horizontal_alignment="right", gap="small"):
            state = "on" if moment["liked"] else "off"
            heart = "♥" if moment["liked"] else "♡"
            with st.container(key=f"like_{state}_{review_id}", width="content"):
                if st.button(f"{heart} {moment['like_count']}", key=f"likebtn_{review_id}", help=t("like")):
                    services.toggle_like(user["id"], review_id)
                    st.rerun()
            with st.container(key=f"comment_{review_id}", width="content"):
                if st.button("\U0001f4ac", key=f"commentbtn_{review_id}", help=t("comment")):
                    _open_chat_or_profile(user, moment)


def _open_chat_or_profile(user, moment):
    """The viewer's own chat about this meal if there is one, else the reviewer."""
    conversation = queries.get_conversation_for_match(moment["match"]["id"])
    if conversation and str(user["id"]) in (str(conversation["seeker_id"]), str(conversation["owner_id"])):
        st.session_state["selected_conversation_id"] = conversation["id"]
        st.switch_page("frontend/pages/conversation.py")
    st.session_state["viewed_user_id"] = moment["reviewer"]["id"]
    st.switch_page("frontend/pages/public_profile.py")
