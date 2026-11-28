# -*- coding: utf-8 -*-
"""Turns a `photo_url` value (an http(s) URL, a repo-relative path, or
empty/None) into something `st.image` -- or raw HTML, via a data URI -- can
show, falling back to a generic placeholder when there's no photo yet."""
import base64
from pathlib import Path

import streamlit as st

REPO_ROOT = Path(__file__).resolve().parent.parent
FALLBACK_AVATAR = str(REPO_ROOT / "assets" / "avatars" / "_fallback.png")
FALLBACK_POST = str(REPO_ROOT / "assets" / "posts" / "_fallback.png")


def resolve(photo_url, fallback):
    if not photo_url:
        return fallback
    if photo_url.startswith("http://") or photo_url.startswith("https://"):
        return photo_url
    path = REPO_ROOT / photo_url
    return str(path) if path.is_file() else fallback  # a missing file never breaks a page


def is_real_photo(photo_url):
    """An upload, a dish photo or a web URL -- generated placeholder art doesn't
    count, and neither does a local file that is missing."""
    url = photo_url or ""
    if url.startswith("http"):
        return True
    return url.startswith(("assets/uploads/", "assets/photos/")) and (REPO_ROOT / url).is_file()


def render_avatar(photo_url, width=48):
    st.image(resolve(photo_url, FALLBACK_AVATAR), width=width)


def render_post_image(photo_url):
    st.image(resolve(photo_url, FALLBACK_POST), width="stretch")


@st.cache_data(show_spinner=False)
def _data_uri_for_local_file(path):
    data = Path(path).read_bytes()
    suffix = Path(path).suffix.lower()
    mime = "image/png" if suffix == ".png" else "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"


def image_src(photo_url, fallback):
    """A src value usable directly in a raw <img> tag: an http(s) URL is
    passed through; a local file is base64-embedded (plain relative paths
    aren't servable by a raw <img> tag the way st.image() can serve them)."""
    resolved = resolve(photo_url, fallback)
    if resolved.startswith("http://") or resolved.startswith("https://"):
        return resolved
    return _data_uri_for_local_file(resolved)
