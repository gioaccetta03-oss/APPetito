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
- The request -> chat flow: `backend/services.request_item()` is the only way to start a
  request (food or meal, both go through `requested` -> `accepted`/`rejected`/`done`, nothing
  auto-accepts). Every match has exactly one `conversations` row and its `messages`. Opening the
  chat IS contacting the person -- never add a separate e-mail/contact display anywhere.
  `accept_request()`/`decline_request()`/`mark_done()` always post a system message
  (`send_message(conversation_id, sender_id=None, ...)`); when a post becomes fully matched, every
  other pending request on it is auto-declined with its own system message. Pages never call
  `services.request_item`/`accept_request`/etc. from anywhere but `post_detail.py`/`conversation.py`.
- `backend/demo_bot.py` is the **only** module allowed to act as someone other than the logged-in
  user (it plays the NPC owner's side when the demo account is the seeker). Its state lives in
  `st.session_state`, not the database, and it's always possible to disable
  (`demo_bot.is_enabled()` / the Settings -> Demo controls toggle) -- never make real app logic
  depend on the bot actually running.
- User-facing strings that are part of navigation, Welcome, or a main button/label go through
  `frontend/i18n.t("key")`, not a hardcoded string -- add the key to **every** language in
  `frontend/i18n.STRINGS`, even if French/Italian just repeat the English for now. Don't invent a
  parallel ad-hoc translation mechanism elsewhere.
- Never show information with colour alone (urgency, status, map markers): pair it with an icon
  or text, so `frontend/theming.py`'s colour-blind palette toggle never hides anything.

## Data conventions

- On `ingredients`, a diet column (`vegan`, `gluten_free`, ...) is `1` if that ingredient is
  **safe** for the diet.
- On `users`, the same column is `1` if the user **needs** that diet.
- A dish is compatible with a diet only if *every* ingredient is safe for it. This is always
  computed (`backend/scoring.dish_diets`), never stored.
- Ratings are the average of received reviews -- computed, never stored. The matching score uses
  a Bayesian-shrunk version instead (toward the community mean), never the raw average or a fixed
  default for unrated users -- see `docs/METHODOLOGY.md`.
- Diet/allergy compatibility is a hard filter (`scoring.is_compatible_with_user`), never a
  component of the matching score. Keep it that way.
- `post_ingredient.weight_kg` is an ingredient's relative share of a dish (not necessarily true
  grams) -- it weights the CO2 estimate in `impact.co2_per_kg_for()`. Equal or missing weights
  fall back to a plain average.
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
