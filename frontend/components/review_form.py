# -*- coding: utf-8 -*-
"""Reviewing a past meal or pick-up: the prompt card at the top of the Feed
and the dialog behind the floating "+ Review" button."""
from html import escape

import streamlit as st

from backend import photos as photo_storage
from backend import services
from frontend.components.avatar import avatar_html
from frontend.i18n import t

MAX_PHOTOS = 3


def _question(pending):
    return t("review_question", title=pending["post"]["title"],
             name=pending["owner"]["name"].split()[0])


def _submit(user, pending, stars, comment, uploads, now):
    match_id = pending["match"]["id"]
    urls = [photo_storage.save_photo(upload, prefix=f"review_{user['id']}_{index}")
            for index, upload in enumerate((uploads or [])[:MAX_PHOTOS])]
    try:
        services.leave_review(match_id, user["id"], pending["owner"]["id"], stars, comment.strip(),
                              now=now, photo_urls=[url for url in urls if url])
    except services.ServiceError as error:
        st.error(str(error))
        return
    st.session_state["review_thanks"] = True
    st.rerun()


def _uploader(key):
    return st.file_uploader(t("add_photos"), type=["jpg", "jpeg", "png"],
                            accept_multiple_files=True, key=key, label_visibility="collapsed")


def review_prompt(user, pending, now):
    """The card asking about the most recent unreviewed match."""
    match_id = pending["match"]["id"]
    with st.container(key="review_prompt"):
        st.markdown(
            f'<div style="display:flex;gap:0.75rem;align-items:center;">'
            f'{avatar_html(pending["owner"], size=42)}'
            f'<div><div style="font-weight:600;font-size:0.92rem;">{escape(_question(pending))}</div>'
            f'<div class="apt-muted">{escape(t("review_invite"))}</div></div></div>',
            unsafe_allow_html=True,
        )
        with st.container(key="review_stars_row", horizontal=True, vertical_alignment="center",
                          horizontal_alignment="distribute"):
            chosen = st.feedback("stars", key=f"prompt_stars_{match_id}")
            with st.popover(f"\U0001f4f7 {t('add_photos')}"):
                uploads = _uploader(f"prompt_photos_{match_id}")
        if chosen is not None:
            comment = st.text_area(t("review_comment"), key=f"prompt_comment_{match_id}",
                                   label_visibility="collapsed", placeholder=t("review_comment"))
            if st.button(t("post_review"), key="prompt_submit", type="primary", width="stretch"):
                _submit(user, pending, chosen + 1, comment, uploads, now)


@st.dialog(" ")
def review_dialog(user, pending_list, now):
    if not pending_list:
        st.write(t("nothing_to_review"))
        return
    index = st.selectbox(t("review_which"), range(len(pending_list)),
                         format_func=lambda i: _question(pending_list[i]), key="dialog_pick")
    pending = pending_list[index]
    match_id = pending["match"]["id"]
    chosen = st.feedback("stars", key=f"dialog_stars_{match_id}")
    comment = st.text_area(t("review_comment"), key=f"dialog_comment_{match_id}")
    uploads = _uploader(f"dialog_photos_{match_id}")
    if st.button(t("post_review"), key="dialog_submit", type="primary",
                 disabled=chosen is None, width="stretch"):
        _submit(user, pending, chosen + 1, comment, uploads, now)
