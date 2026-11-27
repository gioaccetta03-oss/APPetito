-- Upgrades an EXISTING, already-seeded APPetito Supabase database in place.
-- Safe to run more than once: every change is guarded (IF NOT EXISTS / IF EXISTS).
-- Built incrementally as the matching feature set lands -- see the headers below.
--
-- Run this in the Supabase SQL editor. It never drops or rewrites existing rows.

-- ---------------------------------------------------------------------------
-- Step 1: richer user profiles + a pickable named location (Settings).
-- ---------------------------------------------------------------------------
alter table users add column if not exists university text;
alter table users add column if not exists age smallint;
alter table users add column if not exists photo_url text;
alter table users add column if not exists location_name text;
