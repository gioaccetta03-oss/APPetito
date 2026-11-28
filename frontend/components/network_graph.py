# -*- coding: utf-8 -*-
"""The "My Network" ego graph: the user at the centre, direct connections in
a ring around them, and a few second-degree connections (connections of
connections) in an outer ring. Built with Altair (already ships with
Streamlit) -- no extra dependency.

The layout is entirely deterministic: both rings are pre-sorted by exchange
count (backend/queries.get_network) and placed by plain trigonometry, so the
same data always produces the same picture.
"""
import math
from html import escape

import altair as alt
import pandas as pd
import streamlit as st

from frontend.i18n import t
from frontend.theme import active_colors

DIRECT_RADIUS = 1.0
SECOND_RADIUS = 1.85
SECOND_SPREAD_DEG = 50  # how wide each connector's second-degree "fan" is


def _ring_angles(n, start_deg=-90):
    if n <= 0:
        return []
    return [start_deg + i * (360 / n) for i in range(n)]


def _rating_text(rating):
    return f"{rating:.1f}" if rating else t("new_user")


def _build_frames(user, network):
    direct = network["direct"]
    second = network["second_degree"]

    nodes = [{
        "id": str(user["id"]), "label": user["name"].split()[0], "x": 0.0, "y": 0.0,
        "kind": "center", "exchanges": 0, "co2": 0.0, "size_val": 1,
        "tooltip": f"{user['name']} ({t('you')})",
    }]
    edges = []

    angles = {}
    for connection, angle_deg in zip(direct, _ring_angles(len(direct))):
        other = connection["user"]
        angle = math.radians(angle_deg)
        x, y = DIRECT_RADIUS * math.cos(angle), DIRECT_RADIUS * math.sin(angle)
        angles[str(other["id"])] = angle_deg
        nodes.append({
            "id": str(other["id"]), "label": other["name"].split()[0], "x": x, "y": y,
            "kind": "direct", "exchanges": connection["exchanges"], "co2": connection["co2_kg"],
            "size_val": connection["exchanges"],
            "tooltip": (f"{other['name']} · {other.get('university') or ''} · "
                        f"★ {_rating_text(connection['rating'])} · "
                        f"{connection['distance_km']:.1f} km · "
                        f"{connection['exchanges']} exchanges · "
                        f"{connection['co2_kg']:.1f} kg CO2 together"),
        })
        edges.append({"x": 0.0, "y": 0.0, "x2": x, "y2": y,
                      "width": connection["exchanges"], "ring": "direct"})

    # group second-degree nodes by their connector, fanned around that connector's own angle
    by_via = {}
    for connection in second:
        by_via.setdefault(connection["via"], []).append(connection)

    for via_id, group in by_via.items():
        parent_angle = angles.get(str(via_id), 0)
        parent_x = DIRECT_RADIUS * math.cos(math.radians(parent_angle))
        parent_y = DIRECT_RADIUS * math.sin(math.radians(parent_angle))
        spread = _ring_angles(len(group), start_deg=parent_angle - SECOND_SPREAD_DEG / 2) \
            if len(group) > 1 else [parent_angle]
        for connection, angle_deg in zip(group, spread):
            other = connection["user"]
            angle = math.radians(angle_deg)
            x, y = SECOND_RADIUS * math.cos(angle), SECOND_RADIUS * math.sin(angle)
            nodes.append({
                "id": str(other["id"]), "label": other["name"].split()[0], "x": x, "y": y,
                "kind": "second", "exchanges": connection["exchanges"], "co2": 0.0,
                "size_val": max(connection["exchanges"], 1),
                "tooltip": (f"{other['name']} · {other.get('university') or ''} · "
                            f"★ {_rating_text(connection['rating'])} · "
                            f"{connection['distance_km']:.1f} km · "
                            f"{connection['exchanges']} exchanges with a mutual connection"),
            })
            edges.append({"x": parent_x, "y": parent_y, "x2": x, "y2": y,
                          "width": connection["exchanges"], "ring": "second"})

    return pd.DataFrame(nodes), pd.DataFrame(edges)


def render_ego_graph(user, network):
    """Renders the chart via st.altair_chart. Does nothing (no chart, no
    crash) if there are no connections yet -- the caller shows an empty state."""
    if not network["direct"]:
        return
    colors = active_colors()
    dark = st.session_state.get("dark_mode", False)
    text_color = "#eaeaea" if dark else colors["dark_text"]
    center_color = colors["tomato"]

    nodes, edges = _build_frames(user, network)

    base_domain = [-SECOND_RADIUS - 0.35, SECOND_RADIUS + 0.35]
    x_scale = alt.Scale(domain=base_domain)
    y_scale = alt.Scale(domain=base_domain)

    edge_layer = alt.Chart(edges).mark_rule().encode(
        x=alt.X("x:Q", scale=x_scale, axis=None),
        y=alt.Y("y:Q", scale=y_scale, axis=None),
        x2="x2:Q", y2="y2:Q",
        strokeWidth=alt.StrokeWidth("width:Q", scale=alt.Scale(range=[1, 6]), legend=None),
        opacity=alt.Opacity("ring:N", scale=alt.Scale(domain=["direct", "second"], range=[0.55, 0.22]),
                           legend=None),
        color=alt.value(colors["muted_text"]),
    )

    outer_nodes = nodes[nodes["kind"] != "center"]
    node_layer = alt.Chart(outer_nodes).mark_circle(opacity=0.92).encode(
        x=alt.X("x:Q", scale=x_scale, axis=None),
        y=alt.Y("y:Q", scale=y_scale, axis=None),
        size=alt.Size("size_val:Q", scale=alt.Scale(range=[220, 1400]), legend=None),
        color=alt.Color("co2:Q", scale=alt.Scale(scheme="greens"), legend=alt.Legend(title=t("co2_saved"))),
        tooltip=alt.Tooltip("tooltip:N", title=""),
    )

    center_df = nodes[nodes["kind"] == "center"]
    center_layer = alt.Chart(center_df).mark_circle(size=2200, opacity=1, color=center_color).encode(
        x=alt.X("x:Q", scale=x_scale, axis=None),
        y=alt.Y("y:Q", scale=y_scale, axis=None),
        tooltip=alt.Tooltip("tooltip:N", title=""),
    )

    label_layer = alt.Chart(nodes).mark_text(dy=16, fontSize=10, color=text_color).encode(
        x=alt.X("x:Q", scale=x_scale, axis=None),
        y=alt.Y("y:Q", scale=y_scale, axis=None),
        text="label:N",
    )
    center_label = alt.Chart(center_df).mark_text(fontSize=12, fontWeight="bold", color="#FFFFFF").encode(
        x=alt.X("x:Q", scale=x_scale, axis=None),
        y=alt.Y("y:Q", scale=y_scale, axis=None),
        text="label:N",
    )

    chart = (edge_layer + node_layer + center_layer + label_layer + center_label).properties(
        height=360, background="transparent",
    ).configure_view(strokeWidth=0).configure(background="transparent")

    st.altair_chart(chart, width="stretch")
