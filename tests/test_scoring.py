# -*- coding: utf-8 -*-
from datetime import datetime, timedelta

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

    score, components = scoring.match_score(seeker, owner, post, now, owner_rating=4.5)

    assert 0 <= score <= 100
    assert set(components) == set(scoring.WEIGHTS)
    assert all(0 <= value <= 1 for value in components.values())
