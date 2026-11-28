# APPetito

Student food-matching app: book a seat at someone's dinner or pick up food before it expires.
Results are ranked by a personalised match score, with an impact tracker for food and CO2 saved.
ENSAI Hackathon 2026.

## Demo & pitch

- ▶️ [Demo video](docs/APPetito_demo.mp4)
- 📊 [Pitch deck](docs/APPetito_pitch.pdf)

## What it does

The first page has the logo and a login form. There is a single demo account: **Log in** always signs
it in (the e-mail and password boxes come pre-filled for the demo account and are not checked or stored; "Forgot password?" and "Sign up"
only say they aren't available yet). It lands on **Welcome**, split in two:
**I'll set the table** (offer, red) or **Save me a seat** (seek, green). The layout is a phone
screen, centred on a laptop, with a bottom bar: **Feed**, **Map**, **Messages**, **Profile** when
seeking, **Messages** and **Profile** otherwise. Every screen has a header with your avatar and a
⚙️ settings button.

**Seeking:** a Feed ranked by a personalised match score (with a full "why this match?"
breakdown), category pills, filters, and "Moments" (reviews with photos); a map with
approximate pins and search. Asking for food or a seat opens a chat -- **there is no separate
contact step, opening the chat IS contacting them**. The owner accepts or declines within a
deadline (before expiry for food; within 12h and at least 6h before the event for meals); once a
post is full, other pending requests are declined automatically. The exact address, map link and
calendar file appear only after acceptance.

**Offering:** Offer home shows your CO2 total, your current offers and the requests waiting for
you; two forms publish a meal or a food giveaway, with a live allergen notice.

**Payment (simulated):** once a request is accepted, the chat shows a payment card (generic
methods; no money moves and no card or bank details are asked). Free offers say so.

**Match score:** meals count distance, shared interests, language, rating and timing; food
pick-ups only distance, rating and timing (see `docs/METHODOLOGY.md`).

**Profiles** show tables hosted, guests, CO2 saved, photos and reviews; you can follow someone or
send a direct message. **Settings** has the colour-blind palette, best-effort dark mode, language
(EN/FR/IT), location, privacy, profile editing and **Demo controls** (reset data, force a
request, force the bot's reply).

Since there's only one real account in the demo, a **demo bot** (`backend/demo_bot.py`) plays
the other side: a few seconds after the demo user sends a request, that student replies and
accepts (toggle it off in Settings -> Demo controls).

See `docs/DESIGN_ROUND.md` for the differences from the mockups, the team to-dos and the
60-second demo script.

## Project structure

| Path | What's there |
| --- | --- |
| `app.py` | Entry point. `st.navigation(position="hidden")` plus a hand-built bottom nav bar. Must stay at the repo root. |
| `frontend/pages/` | `home` (login), `welcome`, `feed`, `map`, `post_detail`, `messages`, `conversation`, `profile`, `public_profile`, `offer` (offer home), `host_meal`, `give_food`, `settings`. |
| `frontend/components/` | Header, bottom bar, offer card, Moment card, review form, chat bubbles, map pins, profile layout, offer-form blocks, avatar, stars, score breakdown. |
| `frontend/theme.py`, `frontend/icons.py` | Design tokens and global CSS; inline SVG icons and illustrations. |
| `frontend/filters.py` | Filter popover, chips, search and sorting shared by Feed and Map. |
| `frontend/i18n.py` | One `STRINGS` dict + `t()`. English is complete; screen texts are also in French and Italian, some form and settings labels are still English only. |
| `frontend/timefmt.py`, `distance.py`, `photos.py`, `navigation_history.py` | "Tonight, 8 pm" formatting, distance display, image resolving, where a back button returns to. |
| `frontend/style.py`, `frontend/session.py` | The Settings location list and diet labels; the logged-in demo account. |
| `backend/db.py` | The *only* place that touches raw data. Supabase if secrets are set, else the CSVs in `data/`. |
| `backend/queries.py` / `services.py` | Read-only helpers / all writes. Pages call these. |
| `backend/scoring.py`, `impact.py` | Pure functions: diets and allergens, distance, match score; CO2 and impact assumptions. |
| `backend/geo.py`, `calendar_export.py`, `seed_dates.py` | Approximate public locations, `.ics` files, clock-relative demo dates. |
| `backend/demo_bot.py`, `photos.py`, `models.py` | The simulated other side; photo storage; table and column names. |
| `data/*.csv` | Demo data following the mockups (demo account: Pedro). |
| `design/mockups/`, `design/screenshots/` | The designer's mockups and screenshots of the app. |
| `assets/photos/` | Real dish photos, resized and stripped of metadata by `scripts/prepare_photos.py <folder with originals>` (originals are not kept in the repository). |
| `assets/placeholders/` | Placeholder "Photo" tiles. Replace the files (same names) with real photos. |
| `supabase/` | `schema.sql` (fresh install), `migration_002_...` and `migration_003_design.sql` (upgrades), `after_seed.sql`. |
| `scripts/` | `seed_supabase.py`, `generate_placeholder_images.py`, `screenshot_pages.py`. |
| `docs/` | `METHODOLOGY.md` (CO2 and match score), `DESIGN_ROUND.md`. |
| `tests/` | pytest, including `AppTest` smoke tests of every page. `tests/fixtures/data/` is a frozen data set; `test_seed.py` checks the real demo data. |

`frontend/` may import from `backend/`, never the other way round. `backend/` never imports
Streamlit except `db.py` and `photos.py` (storage needs `st.secrets`/the Supabase client).

## Run it locally (Windows)

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

With no Supabase secrets configured, the app runs entirely from `data/*.csv`. This demo mode
always has to keep working. (The map tiles and fonts need internet; everything else does not.)

**Demo dates** are relative to the moment the data is loaded (see `backend/seed_dates.py`).
"Tonight" meals move to tomorrow from 13:30, because requests must be accepted 6 hours ahead.
Restart the app or use Settings -> Demo controls -> Reset demo data before presenting.

### Open it on your phone

Useful to show the demo on an actual phone instead of the laptop-centred frame.

1. Start Streamlit listening on every network interface, not just `localhost`:
   ```powershell
   streamlit run app.py --server.address 0.0.0.0
   ```
2. Find your laptop's IPv4 address:
   ```powershell
   ipconfig
   ```
   Look for the "IPv4 Address" under your active adapter (Wi-Fi or Ethernet), e.g. `192.168.1.42`.
3. On a phone connected to the **same Wi-Fi**, open `http://<that IPv4 address>:8501` in its
   browser (e.g. `http://192.168.1.42:8501`).
4. Windows will likely prompt to allow Python/Streamlit through the firewall the first time --
   allow it (at least for private networks), or the phone won't be able to connect.
5. If the campus Wi-Fi blocks device-to-device traffic (common on shared/eduroam-style
   networks), use a phone hotspot instead: connect the laptop to the phone's hotspot, then
   repeat step 2-3 (the laptop's IP will be on the hotspot's network this time).

Run the tests:

```powershell
pytest -q
```

Regenerate the placeholder photo tiles:

```powershell
python scripts/generate_placeholder_images.py
```

**Screenshots and layout checks** (optional, not in `requirements.txt`):

```powershell
pip install playwright
```

```powershell
playwright install chromium
```

With the app freshly started in another terminal:

```powershell
python scripts/screenshot_pages.py
```

It saves every screen at 390x844 to `design/screenshots/` and checks for errors, the sidebar, the
settings button, the bottom bar and the map's pin card. `--width 1440 --height 900` and
`--colorblind` (add `--out <folder>`) check those variants.

**New dependencies:** `streamlit-folium` and `folium` (the map: it reports which pin was tapped
and can swap pins without resetting zoom). `streamlit` is pinned to an exact version.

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
post columns, post and review photos, likes, follows, direct messages, three ingredients). It
keeps all existing data (one column also becomes optional) and is meant to be safe to run twice.

**Then** run `supabase/migration_004_adjustments.sql` (payment columns and four ingredients; adds
only). Dish photos: `scripts/seed_supabase.py` uploads `assets/photos/` to the public `photos`
bucket when seeding an empty project.

**Then** run `supabase/migration_005_co2_sourcing.sql` (adds `pn_category`/`approximation` and
updates every ingredient's `co2_per_kg`/`co2_source` to real, downloaded Poore & Nemecek/OWID
values -- see `docs/METHODOLOGY.md`; adds columns, updates rows, safe to run more than once).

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
