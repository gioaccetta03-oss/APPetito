# -*- coding: utf-8 -*-
"""Approximate public locations. Pure functions: no database, no Streamlit.

The map never shows where somebody lives. Each post is drawn 150-300 m away
from its real position, in a direction and at a distance derived from the post
id, so the pin stays put between visits (a fresh random offset every time
could be averaged back to the true address).
"""
import hashlib
from math import cos, pi, radians, sin

MIN_OFFSET_M = 150
MAX_OFFSET_M = 300
_METRES_PER_DEGREE_LAT = 111_320
_SALT = "appetito-public-location"


def public_coordinates(lat, lng, post_id):
    """(lat, lng) to show publicly for the post with this id."""
    lat, lng = float(lat), float(lng)
    digest = hashlib.sha256(f"{_SALT}:{post_id}".encode()).digest()
    angle = int.from_bytes(digest[:4], "big") / 2**32 * 2 * pi
    fraction = int.from_bytes(digest[4:8], "big") / 2**32
    distance = MIN_OFFSET_M + fraction * (MAX_OFFSET_M - MIN_OFFSET_M)
    north = distance * cos(angle) / _METRES_PER_DEGREE_LAT
    east = distance * sin(angle) / (_METRES_PER_DEGREE_LAT * cos(radians(lat)))
    return lat + north, lng + east
