# -*- coding: utf-8 -*-
"""Pure functions: no Streamlit, no database. Given plain data, return a number.

This is what the tests in tests/test_scoring.py check directly.
"""
from math import exp, radians, sin, cos, sqrt, atan2

from backend.models import DIET_COLUMNS

EARTH_RADIUS_KM = 6371.0

# Diet/allergy compatibility is a HARD FILTER (see is_compatible_with_user,
# used by frontend/filters.py), never a component of the score below -- an
# incompatible dish isn't "scored lower", it's excluded entirely.

# Weights for the overall matching score. Each set MUST sum to 1 -- see
# tests/test_scoring.py::test_weights_sum_to_one. Every component below is
# normalised to 0..1 before being weighted, so the final score is 0..100.
#
# A meal is a social evening, so who you'd be sitting with matters.
WEIGHTS_MEAL = {
    "distance": 0.25,    # closer is better (exponential decay, see DISTANCE_SCALE_KM)
    "interests": 0.15,   # shared interests (overlap coefficient, see _overlap_coefficient)
    "language": 0.10,    # at least one shared language
    "rating": 0.20,      # owner's rating, Bayesian-shrunk toward the community mean
    "timing": 0.30,      # how soon the meal is
}
# Food to rescue is a short pick-up: shared interests and language don't count.
# The other three keep their meal proportions (25 : 20 : 30), rescaled to 1.
_FOOD_COMPONENTS = ("distance", "rating", "timing")
WEIGHTS_FOOD = {
    key: WEIGHTS_MEAL[key] / sum(WEIGHTS_MEAL[k] for k in _FOOD_COMPONENTS)
    for key in _FOOD_COMPONENTS
}


def weights_for(kind):
    """The weight set for a post of this kind ("food" or "meal")."""
    return WEIGHTS_FOOD if kind == "food" else WEIGHTS_MEAL


# Distance decays exponentially rather than linearly: most students in our
# seed data live within ~2km of each other (Rennes centre), with a couple
# ~9km out (Ker Lann/Bruz) to exercise the distance filter. A 2km scale
# means a ~1.4km walk still scores ~0.5, while the ~9km commuter posts are
# heavily discounted in the score (though still visible via the Closest
# sort or a widened distance filter).
DISTANCE_SCALE_KM = 2.0

# Bayesian shrinkage prior for ratings: a brand-new owner is scored as if
# they already had this many reviews at the community's average rating, so
# zero reviews reads as "average", not as "worst possible" (if ratings were
# defaulted to the minimum) or "best possible" (if defaulted to 5).
RATING_PRIOR_COUNT = 4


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


# allergen name -> the ingredient column that is 0 when the ingredient contains it
ALLERGEN_COLUMNS = {"gluten": "gluten_free", "lactose": "lactose_free", "nuts": "nut_free", "eggs": "egg_free"}


def dish_allergens(ingredients):
    """Which common allergens a dish contains, from the same flags as the diets."""
    return [name for name, column in ALLERGEN_COLUMNS.items()
            if any(not _is_safe(ingredient, column) for ingredient in ingredients)]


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
    """True if a dish is safe for every diet the user needs and every allergy they have.

    A post with no ingredients listed has no diet information, so it is never
    treated as safe for somebody who needs a diet or has an allergy.
    """
    if not ingredients and (user_needed_diets(user) or user_allergies(user)):
        return False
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


def _overlap_coefficient(list_a, list_b):
    """|A n B| / min(|A|, |B|) -- unlike Jaccard, this doesn't penalise a
    user who simply listed many interests: matching all of a short list
    scores 1.0 regardless of how long the other list is."""
    set_a, set_b = set(list_a), set(list_b)
    if not set_a or not set_b:
        return 0.0
    return len(set_a & set_b) / min(len(set_a), len(set_b))


def bayesian_rating(avg_rating, review_count, community_mean, prior_count=RATING_PRIOR_COUNT):
    """Shrinks `avg_rating` toward `community_mean`, weighted by how many
    reviews it's based on (`review_count`). A user with zero reviews
    (`avg_rating=None`) gets exactly the community mean -- not an unfairly
    low score. One with many reviews is barely shrunk at all."""
    if avg_rating is None:
        avg_rating, review_count = community_mean, 0
    return (prior_count * community_mean + review_count * avg_rating) / (prior_count + review_count)


def match_score(seeker, owner, post, now, owner_rating=None, owner_rating_count=0, community_mean_rating=3.5):
    """Weighted 0..100 match score between `seeker` and a post by `owner`.

    Returns (score, components) where components is a dict of the 0..1
    sub-scores that make up the final number -- used for the "why this
    match?" breakdown shown in the UI. Diet/allergy compatibility is never
    part of this score -- see the note above the weight sets.
    `components` only holds the parts used for this kind of post.
    """
    distance_km = haversine_km(seeker["lat"], seeker["lng"], owner["lat"], owner["lng"])
    distance_score = exp(-distance_km / DISTANCE_SCALE_KM)

    interests_score = _overlap_coefficient(_split_list(seeker.get("interests")), _split_list(owner.get("interests")))

    seeker_langs = set(_split_list(seeker.get("languages")))
    owner_langs = set(_split_list(owner.get("languages")))
    language_score = 1.0 if seeker_langs & owner_langs else 0.0

    shrunk_rating = bayesian_rating(owner_rating, owner_rating_count, community_mean_rating)
    rating_score = shrunk_rating / 5.0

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
    weights = weights_for(post["kind"])
    components = {key: components[key] for key in weights}
    score = sum(weights[key] * components[key] for key in weights) * 100
    return round(score, 1), components
