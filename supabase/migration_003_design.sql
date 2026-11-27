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
