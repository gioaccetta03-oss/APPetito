# -*- coding: utf-8 -*-
"""Environmental/economic impact of a saved item. Pure functions, no database.

All assumptions live here, in one place, so they're easy to swap for a
published source later.
"""

# TODO: replace with published value + source
DEFAULT_CO2_PER_KG = 2.5  # kg CO2 saved per kg of food rescued, if ingredients are unknown

# TODO: replace with published value + source
EUROS_PER_KG = 4.0  # average euros a student saves per kg of food rescued

# TODO: replace with published value + source
KG_PER_MEAL_PORTION = 0.4  # assumed weight of one shared meal portion, in kg


def co2_per_kg_for(ingredients):
    """Average co2_per_kg across a dish's ingredients, or the default if unknown."""
    values = [float(ing["co2_per_kg"]) for ing in ingredients if ing.get("co2_per_kg")]
    if not values:
        return DEFAULT_CO2_PER_KG
    return sum(values) / len(values)


def impact_for_kg(weight_kg, ingredients=None):
    """Impact of rescuing `weight_kg` of food: (kg_saved, kg_co2_avoided, euros_saved)."""
    weight_kg = float(weight_kg)
    co2_per_kg = co2_per_kg_for(ingredients or [])
    kg_saved = weight_kg
    kg_co2_avoided = weight_kg * co2_per_kg
    euros_saved = weight_kg * EUROS_PER_KG
    return round(kg_saved, 2), round(kg_co2_avoided, 2), round(euros_saved, 2)


def impact_for_meal_seat(ingredients=None):
    """Impact of one shared meal seat (we don't track the host's exact portion size)."""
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
