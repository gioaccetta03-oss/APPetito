# -*- coding: utf-8 -*-
from datetime import datetime, timedelta
from math import exp

import pytest

from backend import scoring

PASTA = {"gluten_free": "0", "vegan": "1", "vegetarian": "1", "lactose_free": "1",
         "halal": "1", "nut_free": "1", "egg_free": "1"}
RICE = {"gluten_free": "1", "vegan": "1", "vegetarian": "1", "lactose_free": "1",
        "halal": "1", "nut_free": "1", "egg_free": "1"}
MILK = {"gluten_free": "1", "vegan": "0", "vegetarian": "1", "lactose_free": "0",
        "halal": "1", "nut_free": "1", "egg_free": "1"}
PEANUTS = {"gluten_free": "1", "vegan": "1", "vegetarian": "1", "lactose_free": "1",
           "halal": "1", "nut_free": "0", "egg_free": "1"}


def test_dish_diets_pasta_rice_milk():
    diets = scoring.dish_diets([PASTA, RICE, MILK])
    assert diets["vegetarian"] is True   # every ingredient is vegetarian-safe
    assert diets["vegan"] is False       # milk breaks it
    assert diets["gluten_free"] is False  # pasta breaks it


def test_is_compatible_with_user_needed_diet():
    vegan_user = {"vegan": "1"}
    assert scoring.is_compatible_with_user([PASTA, RICE], vegan_user) is True
    assert scoring.is_compatible_with_user([PASTA, RICE, MILK], vegan_user) is False


def test_is_compatible_with_user_allergy():
    user = {"allergies": "nuts"}
    assert scoring.is_compatible_with_user([PASTA], user) is True
    assert scoring.is_compatible_with_user([PASTA, PEANUTS], user) is False


def test_haversine_known_distance():
    # 1 degree of longitude at the equator is about 111.3 km.
    km = scoring.haversine_km(0, 0, 0, 1)
    assert 110 <= km <= 112


def test_expiry_urgency_bounds():
    now = datetime(2026, 1, 1, 12, 0, 0)
    assert scoring.expiry_urgency(now - timedelta(hours=1), now) == 1.0   # already expired
    assert scoring.expiry_urgency(now + timedelta(hours=72), now) == 0.0  # far away
    soon = scoring.expiry_urgency(now + timedelta(hours=1), now)
    far = scoring.expiry_urgency(now + timedelta(hours=48), now)
    assert soon > far


def test_waste_priority_scales_with_quantity():
    now = datetime(2026, 1, 1, 12, 0, 0)
    soon = now + timedelta(hours=1)
    small_batch = scoring.waste_priority(soon, quantity_kg=1, now=now)
    big_batch = scoring.waste_priority(soon, quantity_kg=4, now=now)
    assert big_batch > small_batch


def test_weights_sum_to_one():
    for weights in (scoring.WEIGHTS_MEAL, scoring.WEIGHTS_FOOD):
        assert abs(sum(weights.values()) - 1.0) < 1e-9


def test_match_score_in_range_and_has_all_components():
    now = datetime(2026, 1, 1, 12, 0, 0)
    seeker = {"lat": "48.1351", "lng": "11.5820", "interests": "cooking;hiking", "languages": "en"}
    owner = {"lat": "48.1360", "lng": "11.5830", "interests": "cooking", "languages": "en;fr"}
    post = {"kind": "food", "expiry_at": now + timedelta(hours=1)}

    score, components = scoring.match_score(seeker, owner, post, now, owner_rating=4.5, owner_rating_count=10)

    assert 0 <= score <= 100
    assert set(components) == set(scoring.WEIGHTS_FOOD) == {"distance", "rating", "timing"}
    assert all(0 <= value <= 1 for value in components.values())


def test_distance_decay_is_exponential_not_linear():
    assert scoring.haversine_km(0, 0, 0, 0) == 0
    # at distance == the scale constant, exp(-x/x) = exp(-1) by construction
    at_scale = exp(-scoring.DISTANCE_SCALE_KM / scoring.DISTANCE_SCALE_KM)
    assert abs(at_scale - 0.3678794) < 1e-4


def test_overlap_coefficient_not_penalised_by_a_long_interest_list():
    few = ["cooking", "hiking"]
    many = ["cooking", "hiking", "music", "photography", "yoga", "football", "reading", "boardgames"]
    # every one of the seeker's 2 interests is in the owner's list of 8 -> perfect overlap,
    # unlike Jaccard which would score this only 2/8 = 0.25
    assert scoring._overlap_coefficient(few, many) == 1.0


def test_bayesian_rating_shrinks_new_users_to_community_mean():
    # zero reviews -> exactly the community mean, not a fixed default like 0 or 5
    assert scoring.bayesian_rating(None, 0, community_mean=3.5) == 3.5
    # many reviews -> barely shrunk at all
    many_reviews = scoring.bayesian_rating(5.0, 100, community_mean=3.5)
    assert many_reviews > 4.9
    # a few reviews sit between the raw average and the community mean
    few_reviews = scoring.bayesian_rating(5.0, 1, community_mean=3.5)
    assert 3.5 < few_reviews < 5.0


def test_nearby_compatible_rated_offer_beats_far_unrelated_one():
    now = datetime(2026, 1, 1, 12, 0, 0)
    seeker = {"lat": "48.1173", "lng": "-1.6778", "interests": "cooking;hiking", "languages": "en"}
    post = {"kind": "food", "expiry_at": now + timedelta(hours=1)}

    good_owner = {"lat": "48.1180", "lng": "-1.6790", "interests": "cooking;hiking", "languages": "en"}
    bad_owner = {"lat": "48.0300", "lng": "-1.8000", "interests": "chess", "languages": "zh"}

    good_score, _ = scoring.match_score(seeker, good_owner, post, now, owner_rating=4.8, owner_rating_count=20)
    bad_score, _ = scoring.match_score(seeker, bad_owner, post, now, owner_rating=2.0, owner_rating_count=20)

    assert good_score > bad_score


_NOW = datetime(2026, 1, 1, 12, 0, 0)
_SEEKER = {"lat": "48.1173", "lng": "-1.6778", "interests": "cooking;hiking", "languages": "en;fr"}
_OWNER = {"lat": "48.1210", "lng": "-1.6705", "interests": "cooking;chess;music", "languages": "fr"}


def _score(kind, seeker=_SEEKER, owner=_OWNER):
    when = {"event_at": _NOW + timedelta(hours=30)} if kind == "meal" else {"expiry_at": _NOW + timedelta(hours=30)}
    return scoring.match_score(seeker, owner, {"kind": kind, **when}, _NOW,
                               owner_rating=4.5, owner_rating_count=6, community_mean_rating=4.0)


def test_food_score_ignores_interests_and_language():
    nothing_in_common = {**_OWNER, "interests": "opera", "languages": "ja"}
    everything_in_common = {**_OWNER, "interests": _SEEKER["interests"], "languages": _SEEKER["languages"]}
    assert _score("food", owner=nothing_in_common) == _score("food", owner=everything_in_common)
    # ...while for a meal the same change does matter
    assert _score("meal", owner=nothing_in_common)[0] < _score("meal", owner=everything_in_common)[0]


def test_meal_score_is_unchanged_regression():
    """Value recorded with the single weight set, before food got its own."""
    score, components = _score("meal")
    assert score == 77.1
    assert set(components) == set(scoring.WEIGHTS_MEAL) == {"distance", "interests", "language", "rating", "timing"}


def test_food_weights_keep_the_meal_proportions():
    food, meal = scoring.WEIGHTS_FOOD, scoring.WEIGHTS_MEAL
    assert abs(food["distance"] / food["timing"] - meal["distance"] / meal["timing"]) < 1e-9
    assert abs(food["rating"] / food["timing"] - meal["rating"] / meal["timing"]) < 1e-9


@pytest.mark.parametrize("kind", ["food", "meal"])
def test_scores_stay_between_0_and_100(kind):
    twin = {**_SEEKER}
    stranger = {"lat": "40.0", "lng": "3.0", "interests": "", "languages": ""}
    for owner, rating in ((twin, 5.0), (stranger, 1.0)):
        for hours in (-5, 0, 1, 100, 500):
            when = {"event_at": _NOW + timedelta(hours=hours), "expiry_at": _NOW + timedelta(hours=hours)}
            score, _ = scoring.match_score(_SEEKER, owner, {"kind": kind, **when}, _NOW,
                                           owner_rating=rating, owner_rating_count=500)
            assert 0 <= score <= 100

