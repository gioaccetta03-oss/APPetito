# APPetito

Student food-matching app: book a seat at someone's dinner or pick up food before it expires.
Results are ranked by a personalised match score, with an impact tracker for food and CO2 saved.
ENSAI Hackathon 2026.

## What it does

After a (demo) login, a student picks **Seek** or **Offer**, and **Food** (items at risk of
going to waste) or **Meal** (a dinner invitation). Seekers browse a filterable, sortable list
(and map) of open posts, see *why* a post matches them, and reserve food instantly (first come,
first served) or request a seat at a meal (the host accepts/declines). Every rescued item
updates a running impact tracker: kg of food saved, kg of CO2 avoided, euros saved.

## Project structure

| Path | What's there |
| --- | --- |
| `app.py` | Entry point. Wires up all pages with `st.navigation`. Must stay at the repo root for Streamlit Community Cloud. |
| `frontend/pages/` | One file per screen: `home`, `explore`, `post_detail`, `offer`, `profile`. |
| `frontend/components/` | Shared UI pieces: post card, diet badges, score breakdown, impact metrics. |
| `frontend/style.py` | App name, labels, emojis -- change the look of the app from here. |
| `frontend/session.py` | Who is "logged in" right now (demo mode: picked from a list). |
| `backend/db.py` | The *only* place that touches raw data. Supabase if secrets are set, else the CSVs in `data/`. |
| `backend/models.py` | Table names, statuses, column name constants. |
| `backend/scoring.py` | Pure functions: diet compatibility, distance, urgency, matching score. |
| `backend/impact.py` | Food/CO2/euro impact assumptions, all in one place. |
| `backend/queries.py` | Read-only helpers: load and join data for the pages. |
| `backend/services.py` | All writes (reserve, request/accept/decline, review, create post). Pages call these, never `db` directly. |
| `data/*.csv` | Demo seed data (10 users, 26 ingredients, 20 posts, etc.). |
| `supabase/` | `schema.sql` (run first) and `after_seed.sql` (run after seeding). |
| `scripts/seed_supabase.py` | Loads `data/*.csv` into a real Supabase project. |
| `tests/` | pytest: scoring, impact, services, and a Streamlit `AppTest` smoke test for every page. |

`frontend/` may import from `backend/`, never the other way round. `backend/` never imports
Streamlit except `db.py`.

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

## Connect a real Supabase project (optional)

1. Create a project at [supabase.com](https://supabase.com) and open its SQL editor.
2. Run `supabase/schema.sql`.
3. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and fill in your
   project's URL and key. (`secrets.toml` is gitignored -- never commit it.)
4. Seed the data:
   ```powershell
   $env:SUPABASE_URL = "https://your-project.supabase.co"
   $env:SUPABASE_KEY = "your-service-or-anon-key"
   python scripts/seed_supabase.py
   ```
5. Run `supabase/after_seed.sql` in the SQL editor (fixes up auto-increment sequences after the
   seed script inserted rows with explicit ids).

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
  is safe for it -- this is always computed (`backend/scoring.py`), never stored.
- **Ratings** are the average of the reviews a user has received -- computed, never stored.
- **Timestamps** are naive local time (Europe/Paris), no time zone.
- Table names are plural (`users`, `matches`) to avoid reserved-word collisions.
