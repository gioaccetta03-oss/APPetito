# -*- coding: utf-8 -*-
"""Environmental/economic impact of a saved item. Pure functions, no database.

All assumptions live here, in one place, so they're easy to swap for a
published source later. See docs/METHODOLOGY.md for the full writeup:
the counterfactual we assume, where each number comes from, and its
limitations -- this file only has the short version.
"""

# Counterfactual: a shared item is one the receiver didn't have to buy or
# cook themselves, so we count the emissions/cost of producing *that* item
# as avoided. We do NOT claim it offsets anything beyond that.

# TODO: replace with published value + source
DEFAULT_CO2_PER_KG = 2.5  # kg CO2 saved per kg of food rescued, if ingredients are unknown

# Estimate, not a cited figure -- a rough average grocery price per kg in a
# French university town. Shown in the UI as an estimate.
EUROS_PER_KG = 4.0

# TODO: replace with published value + source
KG_PER_MEAL_PORTION = 0.4  # assumed weight of one shared meal portion, in kg


def co2_per_kg_for(ingredients):
    """A dish's average co2_per_kg, weighted by each ingredient's
    `weight_kg` (its relative share of the dish, from post_ingredient --
    not necessarily true grams). Ingredients with no weight set default to
    an equal share, which makes this the same as a plain average when
    nobody has specified quantities -- see METHODOLOGY.md for why that's
    an acceptable fallback for a demo.
    """
    weighted_sum = 0.0
    total_weight = 0.0
    for ingredient in ingredients:
        if not ingredient.get("co2_per_kg"):
            continue
        weight = float(ingredient.get("weight_kg") or 0) or 1.0
        weighted_sum += float(ingredient["co2_per_kg"]) * weight
        total_weight += weight
    if total_weight == 0:
        return DEFAULT_CO2_PER_KG
    return weighted_sum / total_weight


def impact_for_kg(weight_kg, ingredients=None):
    """Impact of rescuing `weight_kg` of food: (kg_saved, kg_co2_avoided, euros_saved)."""
    weight_kg = float(weight_kg)
    co2_per_kg = co2_per_kg_for(ingredients or [])
    kg_saved = weight_kg
    kg_co2_avoided = weight_kg * co2_per_kg
    euros_saved = weight_kg * EUROS_PER_KG
    return round(kg_saved, 2), round(kg_co2_avoided, 2), round(euros_saved, 2)


def impact_for_meal_seat(ingredients=None):
    """Impact of one shared meal seat. Conservative on purpose: we only count
    the food-production footprint of that one portion (KG_PER_MEAL_PORTION),
    not any wider claim about avoiding a separate meal elsewhere -- see
    METHODOLOGY.md."""
    return impact_for_kg(KG_PER_MEAL_PORTION, ingredients)


def total_impact(weights_kg, ingredients_by_post=None):
    """Sum impact across many rescued items. `weights_kg` is a list of kg amounts.

    `ingredients_by_post`, if given, is a parallel list of ingredient lists
    (used to compute a more accurate average CO2 factor per item).
    """
    ingredients_by_post = ingredients_by_post or [[] for _ in weights_kg]
    kg_saved = kg_co2_avoided = euros_saved = 0.0
    for weight_kg, ingredients in zip(weights_kg, ingredients_by_post):
        kg, co2, euros = impact_for_kg(weight_kg, ingredients)
        kg_saved += kg
        kg_co2_avoided += co2
        euros_saved += euros
    return round(kg_saved, 2), round(kg_co2_avoided, 2), round(euros_saved, 2)
