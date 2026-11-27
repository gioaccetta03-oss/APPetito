# -*- coding: utf-8 -*-
from backend import impact


def test_impact_for_kg_averages_ingredient_co2():
    ingredients = [{"co2_per_kg": "2.0"}, {"co2_per_kg": "4.0"}]
    kg_saved, kg_co2, euros = impact.impact_for_kg(2.0, ingredients)
    assert kg_saved == 2.0
    assert kg_co2 == 2.0 * 3.0  # average of 2.0 and 4.0
    assert euros == round(2.0 * impact.EUROS_PER_KG, 2)


def test_impact_for_kg_falls_back_to_default_co2():
    _, kg_co2, _ = impact.impact_for_kg(1.0, [])
    assert kg_co2 == impact.DEFAULT_CO2_PER_KG


def test_total_impact_sums_across_items():
    kg_saved, _, _ = impact.total_impact([1.0, 2.0, 3.0])
    assert kg_saved == 6.0
