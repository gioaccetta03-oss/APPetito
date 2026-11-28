-- Small adjustments round. Additive only: new columns, nothing dropped, renamed
-- or rewritten. Run after migration_003_design.sql. Safe to run more than once.

-- simulated payment (no real money, no card or bank details are ever stored)
alter table matches add column if not exists paid smallint not null default 0;
alter table matches add column if not exists payment_method text;
alter table matches add column if not exists paid_at timestamp;
