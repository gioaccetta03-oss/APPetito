-- Run this once, right after scripts/seed_supabase.py has finished.
--
-- The seed script inserts rows with explicit ids (taken from data/*.csv),
-- which does not advance each table's auto-increment sequence. Without
-- this, the next real insert from the app would collide with a seeded id.

select setval(pg_get_serial_sequence('users', 'id'), (select max(id) from users));
select setval(pg_get_serial_sequence('ingredients', 'id'), (select max(id) from ingredients));
select setval(pg_get_serial_sequence('posts', 'id'), (select max(id) from posts));
select setval(pg_get_serial_sequence('matches', 'id'), (select max(id) from matches));
select setval(pg_get_serial_sequence('reviews', 'id'), (select max(id) from reviews));
select setval(pg_get_serial_sequence('conversations', 'id'), (select max(id) from conversations));
select setval(pg_get_serial_sequence('messages', 'id'), (select max(id) from messages));
