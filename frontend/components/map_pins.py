# -*- coding: utf-8 -*-
"""SVG map markers: a green bowl pin for meals, a red tub pin for food and a
blue dot for the user. Bowl vs tub keeps them apart without relying on colour.

The map reports a click as the marker's tooltip text, so each tooltip ends
with "#<post id>".
"""
from html import escape

import folium

from frontend.theme import active_colors

_PIN = ("M20 2C10 2 3 9.500 3 19c0 8 6.500 14 13 21 2 2.200 3 4 4 6 1-2 2-3.800 4-6 "
        "6.500-7 13-13 13-21C37 9.500 30 2 20 2z")
_BOWL = '<path d="M11 16h18v2.5H11z" fill="#fff"/><path d="M13.5 19a6.5 6.5 0 0 0 13 0z" fill="#fff"/>'
_TUB = '<path d="M12.5 12.5h15V15h-15z" fill="#fff"/><path d="M14.2 16.5h11.6L24.6 26h-9.2z" fill="#fff"/>'


def _pin_html(color, symbol, selected):
    scale = 1.35 if selected else 1.0
    width, height = round(40 * scale), round(48 * scale)
    halo = f'<circle cx="20" cy="19" r="24" fill="{color}" opacity="0.2"/>' if selected else ""
    html = (
        f'<svg width="{width}" height="{height}" viewBox="0 0 40 48" overflow="visible" '
        f'xmlns="http://www.w3.org/2000/svg">{halo}'
        f'<path d="{_PIN}" fill="{color}" stroke="#fff" stroke-width="2.5"/>{symbol}</svg>'
    )
    return html, width, height


def offer_pin(lat, lng, post, selected=False):
    colors = active_colors()
    is_meal = post["kind"] == "meal"
    html, width, height = _pin_html(colors["leaf"] if is_meal else colors["tomato"],
                                    _BOWL if is_meal else _TUB, selected)
    return folium.Marker(
        location=[lat, lng],
        icon=folium.DivIcon(html=html, icon_size=(width, height), icon_anchor=(width // 2, height - 2),
                            class_name="apt-pin"),
        # invisible: it only carries the post id back from a click
        tooltip=folium.Tooltip(f'{escape(post["title"])} #{post["id"]}', opacity=0),
        z_index_offset=1000 if selected else 0,
    )


def user_dot(lat, lng):
    blue = active_colors()["blue"]
    html = (
        '<svg width="64" height="64" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">'
        f'<circle cx="32" cy="32" r="30" fill="{blue}" opacity="0.16"/>'
        f'<circle cx="32" cy="32" r="9" fill="{blue}" stroke="#fff" stroke-width="4"/></svg>'
    )
    return folium.Marker(
        location=[lat, lng],
        icon=folium.DivIcon(html=html, icon_size=(64, 64), icon_anchor=(32, 32), class_name="apt-me"),
        interactive=False,
    )


def selected_id_from_tooltip(tooltip):
    """The post id at the end of a clicked marker's tooltip, or None."""
    if not tooltip or "#" not in tooltip:
        return None
    post_id = tooltip.rsplit("#", 1)[1].strip()
    return post_id if post_id.isdigit() else None
