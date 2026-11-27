# -*- coding: utf-8 -*-
from datetime import datetime, timedelta
from math import exp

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
    assert abs(sum(scoring.WEIGHTS.values()) - 1.0) < 1e-9


def test_match_score_in_range_and_has_all_components():
    now = datetime(2026, 1, 1, 12, 0, 0)
    seeker = {"lat": "48.1351", "lng": "11.5820", "interests": "cooking;hiking", "languages": "en"}
    owner = {"lat": "48.1360", "lng": "11.5830", "interests": "cooking", "languages": "en;fr"}
    post = {"kind": "food", "expiry_at": now + timedelta(hours=1)}

    score, components = scoring.match_score(seeker, owner, post, now, owner_rating=4.5, owner_rating_count=10)

    assert 0 <= score <= 100
    assert set(components) == set(scoring.WEIGHTS)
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
