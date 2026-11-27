# -*- coding: utf-8 -*-
"""Five small gold stars as inline SVG. Always shown next to the number or
used on a single review, with a text label for screen readers."""
from frontend.theme import COLORS

_PATH = "M12 2l2.9 6.2 6.6.8-4.9 4.6 1.3 6.6L12 17l-5.9 3.2 1.3-6.6L2.5 9l6.6-.8z"
_EMPTY = "#DDD0C8"


def stars_html(rating, size=15):
    filled = int(float(rating) + 0.5)
    stars = "".join(
        f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" style="vertical-align:-2px">'
        f'<path d="{_PATH}" fill="{COLORS["star_gold"] if index < filled else _EMPTY}"/></svg>'
        for index in range(5)
    )
    return f'<span role="img" aria-label="{float(rating):g}/5">{stars}</span>'
