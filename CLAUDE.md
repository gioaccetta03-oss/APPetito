# CLAUDE.md

Guidance for anyone (human or AI) working in this repo during the hackathon.

## Architecture rules

- `frontend/` may import from `backend/`. `backend/` never imports from `frontend/`.
- `backend/` never imports Streamlit, **except** `backend/db.py`, which is allowed to use
  `st.secrets` and `st.cache_resource` (it needs those to pick Supabase vs. CSV mode).
- Pages (`frontend/pages/*.py`) never call `backend/db.py` directly for **writes**. Every
  reservation, acceptance, decline, review, or new post goes through `backend/services.py`.
  Reads can go through `backend/queries.py` (or, for simple lookups like listing ingredients,
  `backend/db.get()` directly is fine).
- `backend/scoring.py` and `backend/impact.py` are pure functions: no database, no Streamlit.
  That's what makes them easy to unit test.

## Data conventions

- On `ingredients`, a diet column (`vegan`, `gluten_free`, ...) is `1` if that ingredient is
  **safe** for the diet.
- On `users`, the same column is `1` if the user **needs** that diet.
- A dish is compatible with a diet only if *every* ingredient is safe for it. This is always
  computed (`backend/scoring.dish_diets`), never stored.
- Ratings are the average of received reviews -- computed, never stored.
- Timestamps are naive local time (Europe/Paris, no time zone), stored as
  `"%Y-%m-%d %H:%M:%S"` strings in CSV mode.
- Table names stay plural (`users`, `matches`) to dodge the reserved words `user`/`match`.

## No brand names

Never mention other companies, products, or brands anywhere -- code, comments, README, UI
text. Keep everything about APPetito itself.

## Running and testing

```powershell
pip install -r requirements.txt
streamlit run app.py   # runs in CSV/demo mode unless .streamlit/secrets.toml is set
pytest -q
```

CSV/demo mode (no Supabase secrets needed) must keep working at every commit -- it's what we
demo with if Supabase or the internet connection has any issue.

## Code freeze

**No new features after Saturday 28 November, 11:00.** After that: bug fixes and polish only.
Everything must be pushed to GitHub by 13:00.
