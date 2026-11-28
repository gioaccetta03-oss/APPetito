-- Small adjustments round. Additive only: new columns, nothing dropped, renamed
-- or rewritten. Run after migration_003_design.sql. Safe to run more than once.

-- simulated payment (no real money, no card or bank details are ever stored)
alter table matches add column if not exists paid smallint not null default 0;
alter table matches add column if not exists payment_method text;
alter table matches add column if not exists paid_at timestamp;

-- ingredients used by the new dishes (1 = safe for that diet)
insert into ingredients (id, name, gluten_free, vegan, vegetarian, lactose_free, halal, nut_free, egg_free, co2_per_kg, co2_source)
select * from (values
  (30, 'Breadcrumbs', 0, 1, 1, 1, 1, 1, 1, 1.4, 'estimate for the demo, not sourced -- TODO verify'),
  (31, 'Wheat Flour', 0, 1, 1, 1, 1, 1, 1, 1.4, 'estimate for the demo, not sourced -- TODO verify'),
  (32, 'Cream', 1, 0, 1, 0, 1, 1, 1, 7.0, 'estimate for the demo, not sourced -- TODO verify'),
  (33, 'Dark Chocolate', 1, 0, 1, 0, 1, 0, 1, 19.0, 'estimate for the demo, not sourced -- TODO verify (may contain milk and nut traces: flagged conservatively)')
) as added
where not exists (select 1 from ingredients existing where existing.name = added.column2 or existing.id = added.column1);

select setval(pg_get_serial_sequence('ingredients', 'id'), (select max(id) from ingredients));
