# APPetito

Student food-matching app: book a seat at someone's dinner or pick up food before it expires.
Results are ranked by a personalised match score, with an impact tracker for food and CO2 saved.
ENSAI Hackathon 2026.

## What it does

A single demo account logs in from a mock student e-mail, then lands on **Welcome**: pick
**Seek** or **Offer**, and **Food** (items at risk of going to waste) or **Meal** (a dinner
invitation). From there, a mobile-style bottom bar takes over: **Feed**, **Map**, **Messages**,
**Profile** (Messages + Profile only, until Seek/Offer has been chosen).

Seekers browse a filterable, sortable Feed/Map (distance, price, diet compatibility, and a time
filter -- expiry window for food, date + time-of-day for meals), see *why* a post matches them
(a full points breakdown), and tap **Request**. That opens a conversation with the owner --
**there is no separate contact/e-mail step, opening the chat IS contacting them**. The owner
accepts or declines from a banner right in that chat, within a deadline (before expiry for food,
within 12h and at least 6h before the event for meals); once a post is fully matched, any other
pending requests on it are automatically declined with a message explaining why. Either side can
mark the exchange done, which prompts a review and counts the impact.

Every name anywhere in the app (Feed cards, chat, Messages, reviews) is clickable and opens that
student's public profile. A ⚙️ icon on your own Profile opens **Settings**: theme (colour-blind
palette, best-effort dark mode), language (EN/FR/IT), your location (a short list of real Rennes-
area spots), privacy (approximate distance only), notifications (demo-only), edit profile, and a
**Demo controls** panel for driving a live demo (reset data, force an incoming request, force the
demo bot's auto-reply).

Since there's only one real account in the demo, a **demo bot**
(`backend/demo_bot.py`) plays the NPC owner's side: a few seconds after the demo user sends a
request to someone else's post, that NPC auto-replies and auto-accepts (toggle it off in
Settings -> Demo controls).

## Project structure

| Path | What's there |
| --- | --- |
| `app.py` | Entry point. `st.navigation(position="hidden")` plus a hand-built bottom nav bar. Must stay at the repo root for Streamlit Community Cloud. |
| `frontend/pages/` | `home` (login), `welcome` (Seek/Offer x Food/Meal), `feed`, `map`, `offer`, `post_detail`, `messages`, `conversation` (the chat), `profile`, `public_profile` (read-only, someone else's), `settings`. |
| `frontend/components/` | Shared UI: post card, diet badges, score breakdown, impact metrics, the bottom nav bar, and `user_link` (the clickable name+avatar used everywhere). |
| `frontend/filters.py` | Shared filter sidebar + matching/sorting logic for Feed and Map. |
| `frontend/i18n.py` | One `STRINGS` dict + `t()` helper. English is complete; French/Italian cover navigation, Welcome, and the main buttons/labels. |
| `frontend/theme.py` | Design tokens, global CSS, colour-blind-safe palette and best-effort dark mode. |
| `frontend/distance.py` | Formats a distance exactly or as a privacy-preserving bucket. |
| `frontend/photos.py` | Resolves a `photo_url` (URL, local path, or empty) into something `st.image`/`st.chat_message` can show. |
| `frontend/style.py` | App name, labels, emojis, the Settings location list -- change the look of the app from here. |
| `frontend/session.py` | Who is "logged in" right now (one demo account; `log_in()`/`log_out()`). |
| `backend/db.py` | The *only* place that touches raw data. Supabase if secrets are set, else the CSVs in `data/`. |
| `backend/models.py` | Table names, statuses, column name constants. |
| `backend/scoring.py` | Pure functions: diet compatibility (hard filter), distance, urgency, the matching score. |
| `backend/impact.py` | Food/CO2/euro impact assumptions, all in one place -- see `docs/METHODOLOGY.md`. |
| `backend/queries.py` | Read-only helpers: load and join data for the pages. |
| `backend/services.py` | All writes: `request_item`, `accept_request`/`decline_request`, `send_message`, reviews, creating posts, Settings updates. Pages call these, never `db` directly. |
| `backend/demo_bot.py` | Simulates the NPC side of a conversation (demo-only, clearly separated from real logic). |
| `backend/photos.py` | Saves an uploaded photo -- Supabase Storage bucket `photos`, or local `assets/uploads/` in CSV mode. |
| `data/*.csv` | Demo seed data (10 users, 26 ingredients, 20 posts, conversations/messages, etc.). |
| `assets/avatars/`, `assets/posts/` | Generated placeholder illustrations (not real photos) -- see `scripts/generate_placeholder_images.py`. |
| `supabase/` | `schema.sql` (fresh install), `migration_002_chat_photos_settings.sql` (upgrade an existing seeded project), `after_seed.sql`. |
| `scripts/seed_supabase.py` | Loads `data/*.csv` into a real Supabase project. |
| `scripts/generate_placeholder_images.py` | Regenerates the avatar/post placeholder images (Pillow). |
| `docs/METHODOLOGY.md` | The CO2 and matching-score methodology in full: assumptions, sources, limitations. |
| `tests/` | pytest: scoring, impact, services, filters, photos, settings, the demo bot, and `AppTest` smoke tests for every page. |

`frontend/` may import from `backend/`, never the other way round. `backend/` never imports
Streamlit except `db.py` and `photos.py` (storage needs `st.secrets`/the Supabase client).

## Run it locally (Windows)

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

With no Supabase secrets configured, the app runs entirely from `data/*.csv` -- no internet
connection or database needed. This demo mode always has to keep working.

Run the tests:

```powershell
pytest -q
```

Regenerate the placeholder images (only needed if you add new seed users/posts):

```powershell
python scripts/generate_placeholder_images.py
```

## Connect a real Supabase project (optional)

**Fresh project:**
1. Create a project at [supabase.com](https://supabase.com) and open its SQL editor.
2. Run `supabase/schema.sql`.
3. In the Supabase dashboard, go to **Storage** and create a **public** bucket named `photos`
   (needed for photo uploads to work).
4. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and fill in your
   project's URL and key. (`secrets.toml` is gitignored -- never commit it.)
5. Seed the data:
   ```powershell
   $env:SUPABASE_URL = "https://your-project.supabase.co"
   $env:SUPABASE_KEY = "your-service-or-anon-key"
   python scripts/seed_supabase.py
   ```
6. Run `supabase/after_seed.sql` in the SQL editor (fixes up auto-increment sequences after the
   seed script inserted rows with explicit ids).

**Already have a seeded project from before this round of changes?** Run
`supabase/migration_002_chat_photos_settings.sql` in the SQL editor instead of `schema.sql` --
it only adds what's new (user columns, `conversations`/`messages`, `posts.photo_url`,
`ingredients.co2_source`) and never touches existing rows. Still create the `photos` Storage
bucket (step 3 above) for uploads to work.

**Then, for the design round,** also run `supabase/migration_003_design.sql` (new profile and
post columns, review photos and likes). It only adds things and is safe to run twice.

From then on, `streamlit run app.py` talks to Supabase instead of the CSVs.

## Deploy on Streamlit Community Cloud

1. Push this repo to GitHub.
2. On [share.streamlit.io](https://share.streamlit.io), create a new app pointing at this repo,
   branch `main`, main file `app.py`.
3. In the app's **Advanced settings**, paste the contents of your `.streamlit/secrets.toml`
   (or leave it empty to run in demo/CSV mode).

## Data conventions

- **Diet flags**: on `ingredients`, `1` means *safe* for that diet. On `users`, `1` means the
  user *needs* that diet. A dish is compatible with a diet only if every one of its ingredients
  is safe for it -- this is a hard filter, always computed (`backend/scoring.py`), never stored,
  and never part of the match score.
- **Ratings** are the average of the reviews a user has received -- computed, never stored. The
  match score uses a Bayesian-shrunk version (toward the community mean) so a brand-new user
  isn't unfairly scored -- see `docs/METHODOLOGY.md`.
- **`post_ingredient.weight_kg`** is an ingredient's relative share of a dish (not necessarily
  true grams) -- used to weight the CO2 estimate. Equal/missing weights fall back to a plain
  average.
- **Timestamps** are naive local time (Europe/Paris), no time zone.
- Table names are plural (`users`, `matches`) to avoid reserved-word collisions.
- **Never mention other companies or brands** anywhere -- code, comments, docs, UI text.
