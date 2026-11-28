# -*- coding: utf-8 -*-
"""Map markers: a semi-transparent filled circle -- an approximate area, not
an exact pin -- with a small bowl/tub icon at its centre so meal vs food
still reads without relying on colour alone. A blue circle marks the user.

The map reports a click as the marker's tooltip text, so each tooltip ends
with "#<post id>".
"""
from html import escape

import folium

from frontend.theme import active_colors

RADIUS_M = 140       # small enough that nearby offers don't overlap into one blob
SELECTED_RADIUS_M = 170
_BOWL = '<path d="M11 16h18v2.5H11z" fill="#fff"/><path d="M13.5 19a6.5 6.5 0 0 0 13 0z" fill="#fff"/>'
_TUB = '<path d="M12.5 12.5h15V15h-15z" fill="#fff"/><path d="M14.2 16.5h11.6L24.6 26h-9.2z" fill="#fff"/>'


def _center_icon(lat, lng, color, symbol, selected):
    """A small circular badge at the exact centre of the area circle, with a
    bowl/tub glyph so the kind is never shown by colour alone."""
    size = 34 if selected else 28
    html = (
        f'<svg width="{size}" height="{size}" viewBox="0 0 40 40" xmlns="http://www.w3.org/2000/svg">'
        f'<circle cx="20" cy="20" r="18" fill="{color}" stroke="#fff" stroke-width="2.5"/>'
        # scale about the badge's own centre (20,20), not the SVG origin --
        # scaling from (0,0) would drag the glyph up and to the left
        f'<g transform="translate(4.4,4.4) scale(0.78)">{symbol}</g></svg>'
    )
    return folium.Marker(
        location=[lat, lng],
        icon=folium.DivIcon(html=html, icon_size=(size, size), icon_anchor=(size // 2, size // 2),
                            class_name="apt-pin"),
        interactive=False,
    )


def offer_pin(lat, lng, post, layer, selected=False):
    """Adds an approximate-area circle + a small kind icon for this post to `layer`."""
    colors = active_colors()
    is_meal = post["kind"] == "meal"
    color = colors["leaf"] if is_meal else colors["tomato"]
    radius = SELECTED_RADIUS_M if selected else RADIUS_M
    folium.Circle(
        location=[lat, lng], radius=radius, color=color, weight=1.5, opacity=0.9,
        fill=True, fill_color=color, fill_opacity=0.32 if selected else 0.25,
        tooltip=folium.Tooltip(f'{escape(post["title"])} #{post["id"]}', opacity=0),
    ).add_to(layer)
    _center_icon(lat, lng, color, _BOWL if is_meal else _TUB, selected).add_to(layer)


def user_dot(lat, lng, layer):
    """Adds the current user's own approximate-area circle + dot to `layer`."""
    blue = active_colors()["blue"]
    folium.Circle(
        location=[lat, lng], radius=RADIUS_M, color=blue, weight=1.5, opacity=0.9,
        fill=True, fill_color=blue, fill_opacity=0.22,
    ).add_to(layer)
    html = (
        '<svg width="18" height="18" viewBox="0 0 18 18" xmlns="http://www.w3.org/2000/svg">'
        f'<circle cx="9" cy="9" r="7" fill="{blue}" stroke="#fff" stroke-width="3"/></svg>'
    )
    folium.Marker(
        location=[lat, lng],
        icon=folium.DivIcon(html=html, icon_size=(18, 18), icon_anchor=(9, 9), class_name="apt-me"),
        interactive=False,
    ).add_to(layer)


def selected_id_from_tooltip(tooltip):
    """The post id at the end of a clicked marker's tooltip, or None."""
    if not tooltip or "#" not in tooltip:
        return None
    post_id = tooltip.rsplit("#", 1)[1].strip()
    return post_id if post_id.isdigit() else None
