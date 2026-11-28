-- Task H: real CO2 figures, downloaded from Our World in Data's
-- "ghg-per-kg-poore" chart (Poore & Nemecek, 2018), in place of the old
-- unsourced/placeholder estimates. Additive (two new columns) + an update
-- of every ingredient's co2_per_kg/co2_source. Safe to run more than once.
-- Run after migration_004_adjustments.sql. See docs/METHODOLOGY.md and
-- data/ingredients.csv for the full mapping and reasoning.

alter table ingredients add column if not exists pn_category text;
alter table ingredients add column if not exists approximation smallint not null default 0;

update ingredients set co2_per_kg = v.co2_per_kg, pn_category = v.pn_category,
  approximation = v.approximation, co2_source = v.co2_source
from (values
  (1, 1.57, 'Wheat & Rye', 1, 'Poore & Nemecek (2018) via Our World in Data (Wheat & Rye category used for a wheat product; approximation)'),
  (2, 4.45, 'Rice', 0, 'Poore & Nemecek (2018) via Our World in Data'),
  (3, 3.15, 'Milk', 0, 'Poore & Nemecek (2018) via Our World in Data'),
  (4, 4.67, 'Eggs', 0, 'Poore & Nemecek (2018) via Our World in Data'),
  (5, 9.87, 'Poultry Meat', 0, 'Poore & Nemecek (2018) via Our World in Data'),
  (6, 99.48, 'Beef (beef herd)', 0, 'Poore & Nemecek (2018) via Our World in Data. The chart gives two beef figures -- "beef herd" (dedicated beef cattle, 99.48 kg CO2eq/kg) and "dairy herd" (beef from culled dairy cows, 33.3 kg CO2eq/kg); most retail beef comes from dedicated beef herds, so that is the one used here'),
  (7, 12.31, 'Pig Meat', 0, 'Poore & Nemecek (2018) via Our World in Data'),
  (8, 3.16, 'Tofu', 0, 'Poore & Nemecek (2018) via Our World in Data'),
  (9, 2.09, 'Tomatoes', 0, 'Poore & Nemecek (2018) via Our World in Data'),
  (10, 0.53, 'Other Vegetables', 1, 'Poore & Nemecek (2018) via Our World in Data (Other Vegetables category used -- lettuce has no category of its own; approximation)'),
  (11, 23.88, 'Cheese', 0, 'Poore & Nemecek (2018) via Our World in Data'),
  (12, 9.0, null, 1, 'Not covered by the public OWID Poore & Nemecek per-kg chart (checked 2026-11-28); demo estimate retained -- approximation'),
  (13, 1.57, 'Wheat & Rye', 1, 'Poore & Nemecek (2018) via Our World in Data (Wheat & Rye category used for a wheat product; approximation)'),
  (14, 3.23, 'Groundnuts', 0, 'Poore & Nemecek (2018) via Our World in Data (peanuts = groundnuts)'),
  (15, 0.43, 'Nuts', 1, 'Poore & Nemecek (2018) via Our World in Data (the Nuts category, not almonds specifically; approximation -- it is low because the methodology credits nut orchards for the carbon they store)'),
  (16, 3.0, null, 1, 'Not covered by the public OWID Poore & Nemecek per-kg chart (checked 2026-11-28); demo estimate retained -- approximation'),
  (17, 0.5, 'Onions & Leeks', 0, 'Poore & Nemecek (2018) via Our World in Data'),
  (18, 0.5, 'Onions & Leeks', 1, 'Poore & Nemecek (2018) via Our World in Data (Onions & Leeks category used -- garlic has no category of its own; approximation)'),
  (19, 0.43, 'Root Vegetables', 0, 'Poore & Nemecek (2018) via Our World in Data'),
  (20, 0.46, 'Potatoes', 0, 'Poore & Nemecek (2018) via Our World in Data'),
  (21, 3.15, 'Milk', 1, 'Poore & Nemecek (2018) via Our World in Data (Milk category used -- yogurt has no category of its own; approximation)'),
  (22, 13.63, 'Fish (farmed)', 1, 'Poore & Nemecek (2018) via Our World in Data (Fish (farmed) category -- salmon is commonly farmed, not species-specific; approximation)'),
  (23, 1.79, 'Other Pulses', 1, 'Poore & Nemecek (2018) via Our World in Data (Other Pulses category -- lentils have no category of their own; approximation)'),
  (24, 1.79, 'Other Pulses', 1, 'Poore & Nemecek (2018) via Our World in Data (Other Pulses category -- chickpeas have no category of their own; approximation)'),
  (25, 0.53, 'Other Vegetables', 1, 'Poore & Nemecek (2018) via Our World in Data (Other Vegetables category used -- herbs have no category of their own; approximation)'),
  (26, 23.88, 'Cheese', 0, 'Poore & Nemecek (2018) via Our World in Data (Cheese category -- not variety-specific)'),
  (27, 23.88, 'Cheese', 0, 'Poore & Nemecek (2018) via Our World in Data (Cheese category -- not variety-specific)'),
  (28, 0.53, 'Other Vegetables', 1, 'Poore & Nemecek (2018) via Our World in Data (Other Vegetables category used -- chili has no category of its own; approximation)'),
  (29, 0.43, 'Apples', 0, 'Poore & Nemecek (2018) via Our World in Data'),
  (30, 1.57, 'Wheat & Rye', 1, 'Poore & Nemecek (2018) via Our World in Data (Wheat & Rye category used for a wheat product; approximation)'),
  (31, 1.57, 'Wheat & Rye', 0, 'Poore & Nemecek (2018) via Our World in Data'),
  (32, 3.15, 'Milk', 1, 'Poore & Nemecek (2018) via Our World in Data (Milk category used -- cream has no category of its own; approximation)'),
  (33, 46.65, 'Dark Chocolate', 0, 'Poore & Nemecek (2018) via Our World in Data')
) as v(id, co2_per_kg, pn_category, approximation, co2_source)
where ingredients.id = v.id;
