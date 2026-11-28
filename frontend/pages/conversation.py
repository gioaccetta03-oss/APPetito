# -*- coding: utf-8 -*-
"""One conversation: pinned event card (with the request's status), the thread
and the composer.

Opening a chat IS contacting the person -- there is no separate e-mail or
contact display anywhere in the app.
"""
from datetime import datetime, timedelta
from html import escape

import streamlit as st

from backend import calendar_export, demo_bot, geo, queries, scoring, services
from backend import photos as photo_storage
from frontend import icons, photos, session, timefmt
from frontend.components.avatar import avatar_html
from frontend.components.chat import chat_css, messages_html
from frontend.components.header import header
from frontend.components.payment_card import payment_card
from frontend.components.post_card import type_label
from frontend.distance import format_distance
from frontend.i18n import t
from frontend.theme import FONT_DISPLAY, active_colors

MEAL_LENGTH = timedelta(hours=2)

session.require_login()
user = session.get_current_user()
BACK = "frontend/pages/messages.py"


def _stop(message):
    header(t("nav_messages"), back_to=BACK, user=user)
    st.info(message)
    st.stop()


conversation_id = st.session_state.get("selected_conversation_id")
if not conversation_id:
    _stop(t("pick_conversation"))
conversation = queries.get_conversation(conversation_id)
if conversation is None:
    _stop(t("conversation_gone"))
if str(user["id"]) not in (str(conversation["seeker_id"]), str(conversation["owner_id"])):
    _stop(t("conversation_denied"))

services.mark_conversation_read(conversation_id, user["id"])

is_owner = str(user["id"]) == str(conversation["owner_id"])
other_user = queries.get_user(conversation["seeker_id"] if is_owner else conversation["owner_id"])
other_first = other_user["name"].split()[0]
match = queries.get_match(conversation["match_id"]) if conversation.get("match_id") else None
post = queries.get_post_detail(match["post_id"]) if match else None


def _role():
    if post is None:
        return ""
    if is_owner:
        return t("role_guest")
    return t("role_host") if post["kind"] == "meal" else t("role_giver")


def _who():
    """Header title slot: their avatar, name (opens their profile), rating and role."""
    with st.container(key="chatwho_row", horizontal=True, vertical_alignment="center", gap="small"):
        st.markdown(avatar_html(other_user, size=40), unsafe_allow_html=True, width="content")
        with st.container(key="chatwho"):
            if st.button(other_first, key=f"user_link_chat_{other_user['id']}"):
                st.session_state["viewed_user_id"] = other_user["id"]
                st.switch_page("frontend/pages/public_profile.py")
            rating = queries.get_user_rating(other_user["id"])
            parts = [f"★ {rating:.1f}" if rating else t("new_user"), _role()]
            st.markdown(f'<div class="apt-sub">{escape(" · ".join(p for p in parts if p))}</div>',
                        unsafe_allow_html=True)


chat_css()
st.markdown("""<style>
.st-key-chatwho_row { flex-wrap: nowrap !important; }
.st-key-chatwho_row > div:first-child { flex: 0 0 auto !important; width: auto !important; }
.stApp .apt-sub { font-size: 0.78rem; opacity: 0.7; margin-top: -0.15rem; line-height: 1.2; }
</style>""", unsafe_allow_html=True)
header("", back_to=BACK, user=user, show_avatar=False, title_widget=_who)


def _place_line(current_match):
    owner_first = (post["owner"] or {}).get("name", "?").split()[0]
    parts = [t("your_place") if is_owner else t("owners_place", name=owner_first)]
    if not is_owner:
        lat, lng = geo.public_coordinates(post["lat"], post["lng"], post["id"])
        parts.append(format_distance(scoring.haversine_km(user["lat"], user["lng"], lat, lng)))
    shared = queries.address_is_shared(current_match)
    parts.append(t("address_shared") if shared else t("address_after_accept"))
    return " · ".join(parts)


def _guest_line(current_match):
    guests = queries.accepted_guest_ids(post["id"])
    seats = t("seats_left", n=post["meal"]["seats_left"])
    if not is_owner and str(user["id"]) in guests:
        others = len(guests) - 1
        if others:
            me = t("you_plus_one" if others == 1 else "you_plus_guests", n=others)
        else:
            me = t("you_only")
        return f"{me} · {seats}"
    return f"{t('guests_count', n=len(guests))} · {seats}"


def _row(icon_name, text):
    st.markdown(
        f'<div style="display:flex;gap:0.6rem;align-items:flex-start;font-size:0.86rem;">'
        f'{icons.icon(icon_name, size=17)}<span>{escape(text)}</span></div>',
        unsafe_allow_html=True,
    )


def event_card(current_match, now):
    with st.container(key="eventcard"):
        kind = post["kind"]
        tag = t("tag_pickup") if kind == "food" else type_label(post)
        st.markdown(
            f'<div style="display:flex;justify-content:space-between;gap:0.5rem;">'
            f'<div class="apt-event-title">{escape(post["title"])}</div>'
            f'<span class="apt-tag-{kind}">{escape(tag)}</span></div>',
            unsafe_allow_html=True,
        )
        if photos.is_real_photo(post.get("photo_url")):
            src = escape(photos.image_src(post["photo_url"], photos.FALLBACK_POST))
            st.markdown(f'<div><img alt="" src="{src}" style="width:100%;height:4.5rem;object-fit:cover;'
                        f'border-radius:16px;display:block;"/></div>', unsafe_allow_html=True)
        if kind == "meal":
            _row("clock", timefmt.day_time(post["event_at"], now))
        else:
            _row("clock", timefmt.pickup_by(queries.parse_ts(post.get("pickup_end") or post["expiry_at"]), now))
        _row("pin", _place_line(current_match))
        address = queries.visible_address(post, current_match)
        if address:
            _row("tag", address)
        if kind == "meal":
            _row("seat", _guest_line(current_match))

        if queries.address_is_shared(current_match):
            _event_actions(current_match, address, now)
        _status(current_match, now)


def _event_actions(current_match, address, now):
    """Exact location and calendar entry: only once the request is accepted."""
    lat, lng = float(post["lat"]), float(post["lng"])
    start = post["event_at"] if post["kind"] == "meal" else queries.parse_ts(
        post.get("pickup_start") or post["expiry_at"])
    if post["kind"] == "meal":
        end = start + MEAL_LENGTH
    else:
        end = queries.parse_ts(post.get("pickup_end") or post["expiry_at"])
        if end <= start:
            start = end - timedelta(hours=1)
    ics = calendar_export.build_ics(f"match-{current_match['id']}", post["title"], start, end,
                                    location=address or f"{lat:.5f}, {lng:.5f}", now=now)
    with st.container(key="event_actions", horizontal=True, gap="small"):
        st.link_button(t("open_in_maps"),
                       f"https://www.openstreetmap.org/?mlat={lat:.5f}&mlon={lng:.5f}#map=18/{lat:.5f}/{lng:.5f}")
        st.download_button(t("add_to_calendar"), ics, file_name="appetito.ics", mime="text/calendar",
                           key="add_to_calendar", on_click="ignore")


def _status(current_match, now):
    status = current_match["status"]
    if status == "requested":
        if not is_owner:
            st.info(t("waiting_for", name=other_first))
            return
        deadline = services.request_deadline(current_match, post)
        too_late = now > deadline
        st.caption(t("answer_by", when=timefmt.day_time(deadline, now))
                   + (f" · {t('deadline_passed')}" if too_late else ""))
        with st.container(key="event_actions_owner", horizontal=True, gap="small"):
            if st.button(t("accept"), key="accept_btn", type="primary", disabled=too_late):
                try:
                    services.accept_request(current_match["id"], now=now)
                    st.rerun(scope="fragment")
                except services.ServiceError as error:
                    st.error(str(error))
            if st.button(f"✕ {t('decline')}", key="decline_btn"):
                services.decline_request(current_match["id"], now=now)
                st.rerun(scope="fragment")
    elif status == "accepted":
        if st.button(t("mark_done"), key="mark_done_btn"):
            services.mark_done(current_match["id"], now=now)
            st.rerun(scope="fragment")
    elif status == "done":
        st.success(t("match_done"))
    elif status == "rejected":
        st.warning(t("match_declined"))


@st.fragment(run_every="3s")
def render_thread():
    demo_bot.fire_due()
    now = datetime.now()
    if match is not None:
        # re-fetch everything on every tick: state may have changed
        post.update(queries.get_post_detail(post["id"]))
        current_match = queries.get_match(match["id"])
        event_card(current_match, now)
        payment_card(current_match, post, user, now)
    # whatever arrives while the chat is open counts as read
    services.mark_conversation_read(conversation_id, user["id"], now=now)
    st.markdown(messages_html(queries.get_messages(conversation_id), user["id"], now),
                unsafe_allow_html=True)


colors = active_colors()
st.markdown(f"""<style>
.stApp .apt-event-title.apt-event-title {{ font-family: {FONT_DISPLAY}; font-weight: 700; font-size: 1.15rem; }}
.apt-tag-meal, .apt-tag-food {{ align-self: flex-start; border-radius: 999px; padding: 0.1rem 0.7rem; font-size: 0.74rem; font-weight: 700; }}
.stApp .apt-tag-meal {{ background: {colors['pale_green']}; color: {colors['leaf']}; }}
.stApp .apt-tag-food {{ background: {colors['pale_red']}; color: {colors['tomato']}; }}
</style>""", unsafe_allow_html=True)
render_thread()


def _send(text, photo_url=None):
    services.send_message(conversation_id, user["id"], text, now=datetime.now(), photo_url=photo_url)


def _share_location():
    # approximate on purpose, same offset rule as the map
    lat, lng = geo.public_coordinates(user["lat"], user["lng"], f"user-{user['id']}")
    link = f"https://www.openstreetmap.org/?mlat={lat:.4f}&mlon={lng:.4f}#map=16/{lat:.4f}/{lng:.4f}"
    _send(f"{t('my_location')} {link}")


with st.container(key="composer"):
    with st.container(key="quickreplies", horizontal=True, gap="small"):
        for key in ("quick_on_my_way", "quick_late"):
            st.button(t(key), key=key, on_click=_send, args=(t(key),))
        st.button(t("quick_location"), key="quick_location", on_click=_share_location)
    with st.container(key="inputrow", horizontal=True, gap="small"):
        with st.container(key="camera", width="content"):
            with st.popover("\U0001f4f7", help=t("attach_photo")):
                upload_round = st.session_state.get("chat_upload_round", 0)
                upload = st.file_uploader(t("attach_photo"), type=["jpg", "jpeg", "png"],
                                          key=f"chat_photo_{conversation_id}_{upload_round}")
                if upload is not None and st.button(t("send_photo"), key="send_photo", type="primary"):
                    url = photo_storage.save_photo(upload, prefix=f"chat_{user['id']}")
                    _send("", photo_url=url)
                    st.session_state["chat_upload_round"] = upload_round + 1  # empties the uploader
                    st.rerun()
        with st.container(key="chatinput"):
            new_text = st.chat_input(t("write_message"), key="chat_text")
        if new_text and new_text.strip():
            _send(new_text.strip())
            st.rerun()
