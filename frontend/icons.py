# -*- coding: utf-8 -*-
"""Inline SVG icons (Lucide-style outline set) + the bowl/tub/tomato
illustrations. No external icon service -- just plain strings."""
from urllib.parse import quote

_ICON_PATHS = {
    "feed": '<rect x="3" y="4" width="18" height="4" rx="1"/><rect x="3" y="10" width="18" height="4" rx="1"/>'
            '<rect x="3" y="16" width="18" height="4" rx="1"/>',
    "map": '<polygon points="3 6 9 3 15 6 21 3 21 18 15 21 9 18 3 21"/><line x1="9" y1="3" x2="9" y2="18"/>'
           '<line x1="15" y1="6" x2="15" y2="21"/>',
    "message": '<path d="M21 11.5a8.4 8.4 0 0 1-8.5 8.4 8.4 8.4 0 0 1-3.8-.9L3 21l1.9-5.7a8.4 8.4 0 0 1-.9-3.8 '
               '8.5 8.5 0 0 1 8.5-8.5A8.5 8.5 0 0 1 21 11.5z"/>',
    "profile": '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 3.5-7 8-7s8 3 8 7"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15 15"/>',
    "pin": '<path d="M21 10c0 6-9 12-9 12s-9-6-9-12a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/>',
    "seat": '<path d="M6 10V5a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v5"/><path d="M4 10h16l-1 10H5z"/>',
    "camera": '<path d="M4 8h3l2-3h6l2 3h3v12H4z"/><circle cx="12" cy="14" r="3.5"/>',
    "send": '<line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/>',
    "search": '<circle cx="11" cy="11" r="7"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>',
    "settings": '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 '
                '2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 '
                '0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 '
                '1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a'
                '2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a'
                '1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 '
                '0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/>',
    "back": '<line x1="19" y1="12" x2="5" y2="12"/><polyline points="12 19 5 12 12 5"/>',
    "heart": '<path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.6l-1-1a5.5 5.5 0 0 0-7.8 7.8l1 1L12 21.2l7.8-7.8 1-1a5.5 '
             '5.5 0 0 0 0-7.8z"/>',
    "comment": '<path d="M21 11.5A8.4 8.4 0 0 1 12 20a8.4 8.4 0 0 1-3.8-.9L3 21l1.9-5.7a8.4 8.4 0 0 1-.9-3.8 8.5 '
               '8.5 0 0 1 8.5-8.5h.5a8.48 8.48 0 0 1 8 8v.5z"/>',
    "photo": '<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/>'
             '<path d="M21 15l-5-5L5 21"/>',
    "tag": '<path d="M20 13l-7 7-9-9V4h7z"/><circle cx="8" cy="8" r="1.5"/>',
    "leaf_solid": '<path d="M12 3c-9 6-9 12 0 18 9-6 9-12 0-18z"/>',
    "chevron_left": '<polyline points="15 18 9 12 15 6"/>',
    "chevron_right": '<polyline points="9 18 15 12 9 6"/>',
    "arrow_right": '<line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/>',
    "arrow_left": '<line x1="19" y1="12" x2="5" y2="12"/><polyline points="12 19 5 12 12 5"/>',
    "check": '<polyline points="20 6 9 17 4 12"/>',
    "x": '<line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>',
    "leaf": '<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10z"/>'
            '<path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 11 13.5 11 13.5"/>',
}


def icon(name, size=22, color="currentColor", stroke_width=2, fill="none"):
    """An outline SVG icon as an HTML string. Use inside st.markdown(unsafe_allow_html=True)."""
    paths = _ICON_PATHS.get(name, "")
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="{fill}" stroke="{color}" '
        f'stroke-width="{stroke_width}" stroke-linecap="round" stroke-linejoin="round" '
        f'style="vertical-align:middle">{paths}</svg>'
    )


def data_uri(name, color="#000000", stroke_width=2):
    """The same icon as a data: URI, for CSS (mask-image / background-image)
    -- the only way to put an SVG inside a Streamlit button or page link."""
    svg = icon(name, size=24, color=color, stroke_width=stroke_width)
    svg = svg.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
    return "data:image/svg+xml," + quote(svg)


def bowl_icon(size=48, color="#FFFFFF"):
    """A steaming bowl -- meals."""
    return f'''<svg width="{size}" height="{size}" viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg">
<path d="M15 8c0 3-2 4-2 7" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>
<path d="M22 8c0 3-2 4-2 7" stroke="{color}" stroke-width="2.5" stroke-linecap="round"/>
<path d="M6 22a18 12 0 0 0 36 0z" fill="{color}"/>
</svg>'''


def tub_icon(size=48, color="#FFFFFF"):
    """A takeaway tub -- food to rescue."""
    return f'''<svg width="{size}" height="{size}" viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg">
<path d="M14 16h20l-2 22a3 3 0 0 1-3 3H19a3 3 0 0 1-3-3z" fill="{color}"/>
<rect x="12" y="10" width="24" height="6" rx="2" fill="{color}"/>
</svg>'''


def tomato_icon(size=48, body="#D9473D", leaf="#4F8A3E", highlight="#F3C2B8"):
    """The appetito logo mark: a wide tomato with an upright stem, three leaves
    and a curved highlight (mockups 00 and 01)."""
    return f'''<svg width="{size}" height="{size}" viewBox="259 238 262 262" fill="none" xmlns="http://www.w3.org/2000/svg">
<ellipse cx="390" cy="389" rx="116.5" ry="104" fill="{body}"/>
<path d="M320 359C328 332 347 314 373 307" stroke="{highlight}" stroke-width="11" stroke-linecap="round"/>
<path d="M390 248.5V296" stroke="{leaf}" stroke-width="15" stroke-linecap="round"/>
<path d="M329 286.5C346 270 368 272 388 288V297C366 303 346 299 329 286.5Z" fill="{leaf}"/>
<path d="M451 286.5C434 270 412 272 392 288V297C414 303 434 299 451 286.5Z" fill="{leaf}"/>
<path d="M390 287C378 302 378 322 390 336C402 322 402 302 390 287Z" fill="{leaf}"/>
</svg>'''
