# -*- coding: utf-8 -*-
"""Round avatar: a real photo if the user has one, else initials on their
avatar_color -- a flat colour circle, crisp at any size, like the mockups."""
from frontend import photos
from frontend.theme import AVATAR_PALETTE, FONT_DISPLAY


def avatar_color_for(user):
    color = user.get("avatar_color") if user else None
    if color:
        return color
    seed = int(user.get("id", 0)) if user and str(user.get("id", "")).isdigit() else 0
    return AVATAR_PALETTE[seed % len(AVATAR_PALETTE)]


def avatar_html(user, size=40):
    """A circular avatar as a raw HTML string -- embed it inside an
    f-string/markdown block (it is not a standalone st.image)."""
    if not user:
        return f'<div style="width:{size}px;height:{size}px;border-radius:50%;background:#ccc;"></div>'

    photo_url = user.get("photo_url")
    if photo_url:
        src = photos.image_src(photo_url, photos.FALLBACK_AVATAR)
        # the generated placeholder avatars are still just initials-on-colour,
        # so only treat a REAL upload/URL as a "photo" worth showing full-bleed
        if photo_url.startswith("http") or "assets/uploads/" in photo_url:
            return (
                f'<img src="{src}" style="width:{size}px;height:{size}px;border-radius:50%;'
                f'object-fit:cover;display:block;" />'
            )

    initials = "".join(part[0].upper() for part in (user.get("name") or "?").split()[:2]) or "?"
    color = avatar_color_for(user)
    font_size = round(size * 0.42)
    return (
        f'<div style="width:{size}px;height:{size}px;border-radius:50%;background:{color};'
        f'display:flex;align-items:center;justify-content:center;color:#fff;'
        f'font-family:{FONT_DISPLAY};font-weight:700;font-size:{font_size}px;flex-shrink:0;">{initials}</div>'
    )
