-- APPetito database schema (Supabase / Postgres).
-- Run this once in the Supabase SQL editor, on a fresh project, before
-- running scripts/seed_supabase.py.
--
-- Conventions:
--   * ingredients.<diet> : 1 = this ingredient is SAFE for that diet.
--   * users.<diet>       : 1 = this user NEEDS that diet.
--   * A dish is compatible with a diet only if every one of its
--     ingredients is safe for it -- that's computed in backend/scoring.py,
--     never stored.
--   * Timestamps are naive local time (Europe/Paris), no time zone.

create table if not exists users (
  id bigint generated always as identity primary key,
  name text not null,
  email text not null unique,
  campus text not null,
  lat double precision not null,
  lng double precision not null,
  bio text,
  languages text,                          -- ';'-separated, e.g. "en;fr"
  interests text,                          -- ';'-separated, e.g. "cooking;hiking"
  gluten_free smallint not null default 0, -- 1 = this user NEEDS this diet
  vegan smallint not null default 0,
  vegetarian smallint not null default 0,
  lactose_free smallint not null default 0,
  halal smallint not null default 0,
  nut_free smallint not null default 0,
  egg_free smallint not null default 0,
  allergies text,                          -- ';'-separated, e.g. "nuts;eggs"
  created_at timestamp not null default now()
);

create table if not exists ingredients (
  id bigint generated always as identity primary key,
  name text not null,
  gluten_free smallint not null default 1, -- 1 = SAFE for this diet
  vegan smallint not null default 1,
  vegetarian smallint not null default 1,
  lactose_free smallint not null default 1,
  halal smallint not null default 1,
  nut_free smallint not null default 1,
  egg_free smallint not null default 1,
  co2_per_kg double precision not null default 0
);

create table if not exists posts (
  id bigint generated always as identity primary key,
  user_id bigint not null references users(id),
  kind text not null check (kind in ('food', 'meal')),
  title text not null,
  description text,
  status text not null default 'open' check (status in ('open', 'matched', 'closed')),
  sealed_packaged smallint,        -- food only: 1 = the sealed/packaged checkbox was ticked
  lat double precision not null,
  lng double precision not null,
  created_at timestamp not null default now()
);

create table if not exists food (
  post_id bigint primary key references posts(id) on delete cascade,
  quantity_kg double precision not null,
  price_eur double precision not null default 0,  -- 0 = free
  expiry_at timestamp not null
);

create table if not exists meals (
  post_id bigint primary key references posts(id) on delete cascade,
  event_at timestamp not null,
  seats_total smallint not null,
  seats_left smallint not null,
  price_eur double precision not null default 0
);

create table if not exists post_ingredient (
  post_id bigint not null references posts(id) on delete cascade,
  ingredient_id bigint not null references ingredients(id),
  weight_kg double precision not null,
  primary key (post_id, ingredient_id)
);

create table if not exists matches (
  id bigint generated always as identity primary key,
  post_id bigint not null references posts(id),
  requester_id bigint not null references users(id),
  status text not null default 'requested'
    check (status in ('requested', 'accepted', 'rejected', 'done')),
  requested_at timestamp not null default now(),
  responded_at timestamp
);

create table if not exists reviews (
  id bigint generated always as identity primary key,
  match_id bigint not null references matches(id),
  reviewer_id bigint not null references users(id),
  reviewee_id bigint not null references users(id),
  rating smallint not null check (rating between 1 and 5),
  comment text,
  created_at timestamp not null default now()
);

-- Replaces the old swipe-card log: one row each time a user opens a post's
-- detail page. Training data for an optional recommendation model later.
create table if not exists views (
  user_id bigint not null references users(id),
  post_id bigint not null references posts(id),
  viewed_at timestamp not null default now()
);
