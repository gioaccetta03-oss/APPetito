# CLAUDE.md

Guidance for anyone (human or AI) working in this repo during the hackathon.

## Styling rules

- Design tokens (colours, fonts, radii, phone width) live in `frontend/theme.py`
  (`COLORS`, `COLORBLIND_COLORS`, `AVATAR_PALETTE`, `FONT_DISPLAY`, `FONT_BODY`);
  read them through `active_colors()`. Never hardcode a brand colour elsewhere.
  `.streamlit/config.toml` mirrors them for native widgets.
- **Colour meaning:** green (`leaf`) = Seek / "Save me a seat" and meals, with a
  bowl icon; red (`tomato`) = Offer / "I'll set the table" and food to rescue,
  with a tub icon. Colour-blind mode swaps them for blue / orange, so always use
  `active_colors()` and never rely on colour alone.
- Call `inject_global_css()` once per run, from `app.py`, **before** the page
  runs (as is `render_bottom_nav`), so a page ending in `st.stop()` keeps its
  styling and bar.
- Every page calls `frontend/components/header.header(...)` once; it provides
  back, title, avatar (-> own profile) and the settings gear.
- Style a specific element with `st.container(key="some_name")` (or a widget's
  own `key=`) and target `.st-key-some_name` -- never rely on auto-generated
  class names. `[class*="st-key-x_"]` also matches widget keys containing `x_`.
- A keyed container sits inside an unnamed layout wrapper: to size it in a flex
  row, target `parent > div:has(> .st-key-name)` too.
- Columns are forced not to wrap, so a real phone looks like the desktop demo.
- **A button's label text lives in a nested `button p`, not on the `<button>`
  itself.** Always add a `button p` selector for `font-size`/`color`.
- Buttons take plain text only: paint SVG icons with CSS masks
  (`icons.data_uri(name)`). A whole clickable card = a transparent button laid
  over it (see `components/post_card.py`).
- A widget value that must survive leaving its page (filters, Settings) goes in
  `filters.SHARED_KEYS`; Streamlit forgets it otherwise.
- After editing a module under `frontend/`, restart `streamlit run` before
  judging the result -- imported modules can stay cached.
- `st.session_state["mode"]` is `"seek"` | `"offer"` | unset -- not a bare
  boolean. Feed/Map require `mode == "seek"`; the bottom nav shows 4 tabs
  (green) for `"seek"`, 2 tabs (red if `"offer"`, muted otherwise) for
  anything else.
- `app.py` keeps `current_page = st.navigation([...])` (don't inline
  `.run()`) so `current_page.url_path` can tell `bottom_nav.py` which tab is
  actually active -- never guess the current page another way.
- Never use a raw HTML `<a href="?...">` for in-app navigation (it reloads
  the session and logs the user out) -- use `st.button`/`st.page_link`/
  `st.switch_page`.
- `streamlit` is pinned to an exact version in `requirements.txt` (not
  `>=`) because the chrome-hiding CSS selectors are version-sensitive.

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
  other pending request on it is auto-declined with its own system message. A new request is only
  sent through `frontend/components/request_action.start_request()` (Feed card button and post
  detail); accept/decline/done are called only from `conversation.py` (and Offer home).
- The match score has one weight set per kind (`scoring.WEIGHTS_MEAL`, `WEIGHTS_FOOD`);
  interests and language never count for food.
- Payment is **simulated**: only through `services.choose_payment_method()` / `mark_paid()`
  (payer only, after acceptance, paid offers only). Never collect card or bank details.
- Back arrows on Profile, Settings and offer details use `navigation_history.go_back`.
- A local picture counts as a real photo only under `assets/uploads/` or `assets/photos/`
  (and only if the file exists); anything else shows the illustration.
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
  or text, so `frontend/theme.py`'s colour-blind palette toggle never hides anything.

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
- Demo CSVs write dates relative to load time (`now-5m`, `day+1 20:00`,
  `next(13:30) 20:00`), see `backend/seed_dates.py`. Quote any CSV value that
  contains a comma.
- A post's exact address (`address_private`) is shown only after acceptance;
  maps use `geo.public_coordinates()` only.
- Tests run on the frozen `tests/fixtures/data/`; `tests/test_seed.py` checks the
  real demo data.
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
