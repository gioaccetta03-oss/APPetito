# -*- coding: utf-8 -*-
"""Pure functions: no Streamlit, no database. Given plain data, return a number.

This is what the tests in tests/test_scoring.py check directly.
"""
from math import radians, sin, cos, sqrt, atan2

from backend.models import DIET_COLUMNS

EARTH_RADIUS_KM = 6371.0

# Weights for the overall matching score. They MUST sum to 1 -- see
# tests/test_scoring.py::test_weights_sum_to_one.
WEIGHTS = {
    "distance": 0.25,    # closer is better
    "interests": 0.15,   # shared interests (Jaccard similarity)
    "language": 0.10,    # at least one shared language
    "rating": 0.20,      # owner's average review rating
    "timing": 0.30,      # food: how urgent the expiry is / meal: how soon it is
}


def haversine_km(lat1, lng1, lat2, lng2):
    """Great-circle distance between two lat/lng points, in kilometres."""
    lat1, lng1, lat2, lng2 = (radians(float(v)) for v in (lat1, lng1, lat2, lng2))
    dlat = lat2 - lat1
    dlng = lng2 - lng1
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlng / 2) ** 2
    return 2 * EARTH_RADIUS_KM * atan2(sqrt(a), sqrt(1 - a))


def _is_safe(ingredient, diet_column):
    return str(ingredient.get(diet_column, "1")) == "1"


def dish_diets(ingredients):
    """Which diets (from DIET_COLUMNS) a dish is compatible with.

    `ingredients` is a list of ingredient rows (dicts). A dish is compatible
    with a diet only if EVERY ingredient is safe for that diet. A dish with
    no ingredients listed is treated as compatible with everything.
    """
    return {
        column: all(_is_safe(ingredient, column) for ingredient in ingredients)
        for column in DIET_COLUMNS
    }


def user_needed_diets(user):
    """Diet columns this user needs (their flag == 1)."""
    return [column for column in DIET_COLUMNS if str(user.get(column, "0")) == "1"]


def user_allergies(user):
    """User's allergies as a lowercase list, from the ';'-separated text column."""
    text = (user.get("allergies") or "").strip()
    return [item.strip().lower() for item in text.split(";") if item.strip()]

# Maps a free-text allergy to the ingredient diet column that guards against it.
ALLERGY_TO_DIET_COLUMN = {
    "nuts": "nut_free",
    "eggs": "egg_free",
}


def is_compatible_with_user(ingredients, user):
    """True if a dish is safe for every diet the user needs and every allergy they have."""
    diets = dish_diets(ingredients)
    for column in user_needed_diets(user):
        if not diets.get(column, True):
            return False
    for allergy in user_allergies(user):
        column = ALLERGY_TO_DIET_COLUMN.get(allergy)
        if column and not diets.get(column, True):
            return False
    return True


def expiry_urgency(expiry_at, now):
    """0..1: how urgent a food item is. 1 = already expired, fading out to 0 at 72h away."""
    hours_left = (expiry_at - now).total_seconds() / 3600
    if hours_left <= 0:
        return 1.0
    if hours_left >= 72:
        return 0.0
    return 1 - (hours_left / 72)


def waste_priority(expiry_at, quantity_kg, now):
    """Urgency x quantity factor: big, soon-to-expire batches are surfaced first."""
    quantity_factor = min(float(quantity_kg) / 5.0, 1.0)  # caps out at 5kg
    return expiry_urgency(expiry_at, now) * quantity_factor


def meal_soonness(event_at, now):
    """0..1: how soon a meal is. 1 = starting right now, 0 once it's 7 days away (or past)."""
    hours_until = (event_at - now).total_seconds() / 3600
    if hours_until <= 0 or hours_until >= 168:
        return 0.0
    return 1 - (hours_until / 168)


def _split_list(text):
    return [item.strip().lower() for item in (text or "").split(";") if item.strip()]


def _jaccard(list_a, list_b):
    set_a, set_b = set(list_a), set(list_b)
    if not set_a and not set_b:
        return 0.0
    return len(set_a & set_b) / len(set_a | set_b)


def match_score(seeker, owner, post, now, owner_rating=None):
    """Weighted 0..100 match score between `seeker` and a post by `owner`.

    Returns (score, components) where components is a dict of the 0..1
    sub-scores that make up the final number -- used for the "why this
    match?" breakdown shown in the UI.
    """
    distance_km = haversine_km(seeker["lat"], seeker["lng"], owner["lat"], owner["lng"])
    distance_score = max(0.0, 1 - min(distance_km / 10.0, 1.0))  # 0km -> 1, 10km+ -> 0

    interests_score = _jaccard(_split_list(seeker.get("interests")), _split_list(owner.get("interests")))

    seeker_langs = set(_split_list(seeker.get("languages")))
    owner_langs = set(_split_list(owner.get("languages")))
    language_score = 1.0 if seeker_langs & owner_langs else 0.0

    rating_score = (owner_rating / 5.0) if owner_rating else 0.6  # no reviews yet: neutral default

    if post["kind"] == "food":
        timing_score = expiry_urgency(post["expiry_at"], now)
    else:
        timing_score = meal_soonness(post["event_at"], now)

    components = {
        "distance": distance_score,
        "interests": interests_score,
        "language": language_score,
        "rating": rating_score,
        "timing": timing_score,
    }
    score = sum(WEIGHTS[key] * components[key] for key in WEIGHTS) * 100
    return round(score, 1), components
