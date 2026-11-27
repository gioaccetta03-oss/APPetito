-- Upgrade an already seeded project for the design round. Only adds things:
-- no existing row is changed or removed. Safe to run more than once.

alter table users add column if not exists study_year_programme text;
alter table users add column if not exists avatar_color text;

alter table posts add column if not exists meal_type text check (meal_type in ('lunch', 'dinner'));
alter table posts add column if not exists pickup_start timestamp;
alter table posts add column if not exists pickup_end timestamp;

alter table reviews add column if not exists photos text;

create table if not exists review_likes (
  user_id bigint not null references users(id),
  review_id bigint not null references reviews(id) on delete cascade,
  primary key (user_id, review_id)
);

alter table posts add column if not exists address_private text;
alter table messages add column if not exists photo_url text;

alter table users add column if not exists host_tags text;
alter table conversations alter column match_id drop not null;

create table if not exists follows (
  follower_id bigint not null references users(id),
  followed_id bigint not null references users(id),
  primary key (follower_id, followed_id)
);

alter table posts add column if not exists bag_description text;
alter table posts add column if not exists best_before_note text;

create table if not exists post_photos (
  post_id bigint not null references posts(id) on delete cascade,
  url text not null,
  position smallint not null default 0,
  primary key (post_id, position)
);

-- ingredients added for the design round
insert into ingredients (id, name, gluten_free, vegan, vegetarian, lactose_free, halal, nut_free, egg_free, co2_per_kg, co2_source)
select * from (values
  (27, 'Parmesan', 1, 0, 0, 0, 1, 1, 1, 21.0, 'estimate for the demo, not yet sourced -- TODO verify (taken equal to cheese)'),
  (28, 'Chili',    1, 1, 1, 1, 1, 1, 1, 0.5,  'estimate for the demo, not yet sourced -- TODO verify'),
  (29, 'Apple',    1, 1, 1, 1, 1, 1, 1, 0.4,  'estimate for the demo, not yet sourced -- TODO verify')
) as added
where not exists (select 1 from ingredients existing where existing.name = added.column2);

select setval(pg_get_serial_sequence('ingredients', 'id'), (select max(id) from ingredients));
