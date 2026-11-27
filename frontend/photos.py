# -*- coding: utf-8 -*-
"""Turns a `photo_url` value (an http(s) URL, a repo-relative path, or
empty/None) into something `st.image` can actually show, falling back to a
generic placeholder when there's no photo yet."""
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
    return str(REPO_ROOT / photo_url)


def render_avatar(photo_url, width=48):
    st.image(resolve(photo_url, FALLBACK_AVATAR), width=width)


def render_post_image(photo_url):
    st.image(resolve(photo_url, FALLBACK_POST), use_container_width=True)
