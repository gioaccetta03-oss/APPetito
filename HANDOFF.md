# HANDOFF — design/mockup redesign, steps 1-8 done, next is step 9

A new session should read this file fully before touching anything else.

## Task summary

We're reskinning APPetito (an ENSAI-hackathon student food-sharing app) to
match hand-drawn mockups in `design/mockups/` (11 PNGs: logo, welcome,
feed, map, messages, chat, profile x2, offer-home, host-a-meal,
give-away-food). The engine (matching score, CO2 impact, request/chat flow,
demo bot, i18n, Supabase/CSV dual mode) already worked before this prompt
and must NOT be rebroken. This prompt is UI + a handful of new
features/schema fields the mockups imply.

Approved implementation order (from the user):
1. ✅ design system + global CSS + header + bottom bar fixes + remove sidebar/filters popover + gear everywhere
2. ✅ welcome screen (matches `02-welcome.png`, checked at 390x844 and 1440x900)
3. ✅ feed cards + pills + review prompt + moments + FAB
4. ✅ map with custom clickable pins + bottom card
5. ✅ messages list + chat restyle (pinned card, quick replies, photos, calendar/maps)
6. ✅ profile (stats, follow, message, photos/reviews tabs) + Settings restyle
7. ✅ Offer home + Host a meal + Give away food forms
8. ✅ post detail restyle
9. ⬜ **(next)** seed data aligned to the mockups (Giulia/Marco/Sara/Anna/Luca/Tom)
10. ⬜ tests + Playwright screenshots + doc updates

## This machine

- The old `.venv` pointed to another PC. Python 3.13 and Git were installed
  with winget (user-approved) and `.venv` was rebuilt from `requirements.txt`
  plus `pytest`.
- `git` may not be on PATH in an already-open shell: use
  `& "$env:ProgramFiles\Git\cmd\git.exe"`. No global git identity is set;
  commits pass `-c user.name=... -c user.email=...`. Nothing has been pushed.
- Mockups are in `design/mockups/` (copied from the user's
  `Downloads\Appetito-schermate` folder); `assets/logo.png` is `01-logo.png`.
- `.claude/launch.json` (ignored by git) starts the app on port 8501.
  **Restart the server after editing `frontend/` modules** before judging CSS.

## What steps 1-2 delivered (this session)

- `components/header.py`: rewritten. Back (chevron SVG), title, round avatar
  (clickable -> own profile; red in offer mode), gear (SVG). Wired into every
  page except login. Options: `show_avatar=False, center_title=True`
  (profile), `on_dark=True` (welcome).
- `components/bottom_nav.py`: SVG outline icons via CSS mask, safe-area
  padding, unread dot on Messages. Welcome always gets the 2-tab bar.
- `theme.py`: Inter really applies now, white text on primary buttons,
  `stHeader` removed, style-only blocks add no gap, columns never stack
  (before this, the bottom bar stacked vertically on a phone).
- `app.py`: CSS and bar render BEFORE the page, so `st.stop()` pages keep both.
- Welcome: full height, no scroll, rounded-square tomato, titles flush
  left/right (`st.button(..., width="stretch")` fixed the old alignment bug).
- Tests: 85 passing (new: gear on every page, avatar -> profile, welcome tabs).

## Current architecture (brief)

```
app.py                          # st.navigation + global CSS + bottom nav
frontend/
  theme.py                      # design tokens, inject_global_css()
  icons.py                      # inline SVG icon set
  i18n.py                       # STRINGS dict + t()
  distance.py                   # privacy-bucketed distance formatting
  photos.py                     # photo_url resolution (st.image + raw <img> via data URI)
  filters.py                    # shared Feed/Map filter popover + compute_rows()
  session.py                    # single demo-account login (log_in/log_out)
  style.py                      # LOCATIONS dict, DIET_LABEL, APP_NAME (legacy, pre-dates theme.py)
  components/
    header.py, bottom_nav.py, avatar.py, user_link.py,
    post_card.py, diet_badges.py, score_breakdown.py, impact_metrics.py
  pages/
    home.py (login) -> welcome.py (mode picker) -> feed.py/map.py (Seek) | offer.py (Offer)
    post_detail.py, messages.py -> conversation.py (chat)
    profile.py (own) / public_profile.py (someone else's, read-only)
    settings.py
backend/
  db.py, models.py, scoring.py, impact.py, queries.py, services.py,
  demo_bot.py, photos.py (storage, separate from frontend/photos.py which
  is display-only)
data/*.csv, assets/{avatars,posts}/*.png (Pillow-generated placeholders)
supabase/ schema.sql, migration_002_chat_photos_settings.sql
  (migration_003_design.sql NOT created yet -- no schema changes
  so far; it'll be needed starting around step 6/7 for
  users.study_year_programme/host_tags/avatar_color, posts.address_private/
  public_lat/public_lon/meal_type/bag_description/best_before_note/
  pickup_start/pickup_end, post_photos, review_likes, follows,
  conversations.match_id nullable, messages.photo_url)
docs/METHODOLOGY.md
tests/ (pytest + AppTest smoke tests)
```

### Session-state keys in play (exact names)

- `user_id` — the logged-in demo account's id (string), set by `session.log_in()`
- `mode` — `"seek"` | `"offer"` | unset. **Renamed this session** from a bare `"active"` boolean-ish flag. Set in `welcome.py` when an arrow/title is clicked. Read by `feed.py`/`map.py` (must equal `"seek"` or they bounce to Welcome) and `bottom_nav.py` (picks tab set + active colour).
- `preferred_kind` — `"food"` | `"meal"`, a default hint for Feed's kind pill / Offer's kind radio (still used by the OLD offer.py radio; will likely be replaced once step 7 builds the two-big-cards Offer home)
- `selected_post_id`, `selected_conversation_id`, `viewed_user_id` — cross-page navigation state (pre-existing, unchanged this session)
- `filter_kind_label`, `filter_max_distance`, `filter_max_price`, `filter_only_compatible`, `filter_expiry_window`, `filter_meal_date`, `filter_meal_picked_date`, `filter_meal_time_range`, `filter_sort_by` — filter widget state (pre-existing, unchanged)
- `colorblind_theme`, `dark_mode` — Settings toggles, read by `theme.active_colors()`/`inject_global_css()`
- `language` — Settings selectbox, read by `i18n.current_language()`
- `demo_bot_enabled`, `demo_bot_due`, `privacy_approx_distance`, `notifications_enabled` — pre-existing Settings/demo-bot state, unchanged

### Design tokens actually in use (`frontend/theme.py`)

```python
COLORS = {
    "tomato": "#D9473D", "leaf": "#4F8A3E", "cream": "#FFF6EC", "white": "#FFFFFF",
    "dark_text": "#2B201C", "muted_text": "#7A6A62", "pale_green": "#E4EEDD",
    "pale_red": "#F8E1DC", "pale_yellow": "#F2E6C9", "star_gold": "#E9A23B", "blue": "#3B7BD9",
}
COLORBLIND_COLORS = {"tomato": "#E69F00", "leaf": "#0072B2"}
AVATAR_PALETTE = ["#D9473D", "#3B7BD9", "#E9A23B", "#8B5FBF", "#4F8A3E"]
FONT_DISPLAY = "'Fredoka', sans-serif"
FONT_BODY = "'Inter', sans-serif"
RADIUS_CARD = "24px"
RADIUS_PILL = "999px"
PHONE_WIDTH = "440px"
```
`pale_yellow` and `blue` are defined but not yet used anywhere (reserved for later steps — map user-location dot should use `blue`, per the brief).

## What step 3 delivered

- `pages/feed.py`: review prompt (`components/review_form.py`, also the FAB's
  dialog), `st.pills` categories + icon-only filter popover, offer cards
  (`components/post_card.offer_card` + `card_css()`, also used by Map and
  public profile), Moments (`components/moment_card.py`), floating button.
- `components/request_action.start_request()` is the one way pages send a request.
- `frontend/timefmt.py` (translated "Tonight, 8 pm", "2 h ago"), `components/stars.py`.
- Backend: `reviews.photos`, `review_likes` + `db.delete()`, `toggle_like`,
  `get_pending_reviews`, `get_moments`, `meal_type`; `schema.sql` and
  `migration_003_design.sql` created (**append later schema changes to it**).
- Known differences: Add photos / comment appear as a popover and a text box
  after picking stars, then a "Post review" button; stars are Streamlit's
  outline stars; distances stay bucketed while the privacy setting is on.
- Cards show `university` until `study_year_programme` is seeded (step 9), and
  Moments have no photos until step 9 seeds them.
- Tests: 98 passing (`tests/test_feed.py` new).

## What step 4 delivered

- `pages/map.py` + `components/map_pins.py`; `backend/geo.public_coordinates`
  (150-300 m, deterministic from post id; computed, no new columns).
- `streamlit-folium` (chosen: reports the clicked marker, and
  `feature_group_to_add` swaps pins without resetting zoom/position). The post
  id rides in an invisible marker tooltip.
- Tiles: standard OpenStreetMap at 65% opacity. The pale CARTO style now needs
  an API key, so it differs from the mockup (busier map). Credit line shown.
- `filters.keep_filter_state()` (called in app.py) keeps filters, category and
  search when switching Feed/Map. Add new shared widget keys to `SHARED_KEYS`.
- `header(..., title_widget=fn)` puts a widget (map search) in the title slot.
- Map height is fixed at 795 px; on taller windows a cream strip shows below.
- Tests: 162 passing (`tests/test_map.py` new).

## What step 5 delivered

- `pages/messages.py` (pills, Today/Earlier, whole row opens the chat, avatar
  opens the profile) on `queries.get_inbox()` -- it already copes with a
  conversation that has no `match_id` ("Direct message"), needed in step 6.
- `pages/conversation.py` + `components/chat.py`: person in the header, pinned
  event card with request status, bubbles, quick replies, photo popover, fixed
  composer above the bar. `conversation.py` still assumes `post` exists in the
  event card only when `match` exists, so direct chats show no card.
- `backend/calendar_export.py` (.ics). Exact address (`posts.address_private`),
  map link and calendar only after acceptance (`queries.visible_address`).
- Schema/migration: `posts.address_private`, `messages.photo_url`.
- Differences: camera opens a popover with an uploader and a "Send photo"
  button; send button is Streamlit's chat input arrow; the bottom bar stays in
  the chat (the brief wants it; the chat mockup hides it).
- Tests: 174 passing (`tests/test_chat.py` new).

## What step 6 delivered

- `components/profile_view.render_profile(viewer, person)` used by both
  profile pages; own profile adds My offers / My requests / personal impact
  expanders (the old review forms are gone: reviews come from the Feed).
- `follows` table, `toggle_follow`, `open_direct_conversation`,
  `get_user_stats` (giver side), `get_user_photos`, `users.host_tags`;
  `conversations.match_id` nullable (schema + migration_003).
- `frontend/navigation_history.back_page(url_path)`: back returns to the page a
  detail page was opened from. Use it for post detail in step 8.
- Settings: grouped white cards, no third-party names. Most Settings labels
  below the section titles are still English only.
- Theme now stops Streamlit from squeezing custom HTML blocks (global rule).
- Tests: 183 passing (`tests/test_profile.py` new).

## What step 7 delivered

- `pages/offer.py` (home), `pages/host_meal.py`, `pages/give_food.py`
  (both registered in app.py), `components/offer_form.py`.
- `post_photos`, `posts.bag_description/best_before_note` and the pick-up /
  address fields saved by `create_*_post`; `get_offer_board`, `offer_status`,
  `scoring.dish_allergens`; ingredients 27-29 (Parmesan, Chili, Apple, CO2
  values are **unsourced estimates**, labelled as such).
- Safety change: a post with no ingredients is no longer "compatible" for
  somebody with a diet need or allergy.
- `.streamlit/config.toml` theme now mirrors the design tokens.
- Differences: ingredient chips sit inside the search box (one multiselect);
  photos use the styled native uploader; Day is a dropdown; food requests also
  get an Accept row on Offer home; quantity and price are under "More options".
- Tests: 200 passing (`tests/test_offer.py` new).

## What step 8 delivered

- `pages/post_detail.py`: hero photo/illustration, owner, facts, ingredients and
  allergens, translated "Why this match?", approximate-area mini map (a 300 m
  circle), CTA via `request_action`; back returns to where you came from.
- Removed unused `components/user_link.py` and `diet_badges.py` (README and the
  CLAUDE.md "clickable names" wording may still mention `user_link`).
- Tests: 200 passing.

## Gotchas (apply to later screens)

- `[class*="st-key-x_"]` also matches widget keys containing `x_` (a card
  styled as `offer_` also styled the button `offer_open_1`). Use unique prefixes.

1. A button's label is in `button p`: style `font-size`/`color` there too.
2. Each keyed container sits in an unnamed `stLayoutWrapper`; for flex sizing
   target `parent > div:has(> .st-key-name)`.
3. Buttons only take plain-text labels: paint SVG icons with CSS
   (`icons.data_uri(name)` as `mask`), as header and bottom bar do.
4. Use `width="stretch"` on a button to make it fill its row.
5. `st_folium()` returns `last_object_clicked_tooltip`: put the post id in each
   marker tooltip (step 4). `streamlit-folium` is already in requirements.
6. `header()` must be called only once per run (fixed widget keys).

## Open items

- Community impact block was removed from Welcome and not re-homed (ask user).
- `style.APP_NAME`/`style.TAGLINE` may be dead code.
- Feed distances are measured to the owner's exact position (shown bucketed).
- A few strings are still English only (Offer form, post detail, Settings
  details, profile's "post is live" message).
- The demo user is still "Luca Moretti"; becomes Giulia in step 9.
- Playwright not installed (step 10). Screens so far were checked in the
  built-in browser; colour-blind and dark mode were not re-checked visually.

## Next actions

1. `pytest -q` (expect 200 passed), then start the app.
2. **Step 9, seed data (brief section 4). Settle these first:**
   - **Seed dates are fixed** (26-29 Nov), and Feed/Map do not hide posts whose
     time has passed: by Saturday afternoon several are stale. Plan: in CSV
     mode resolve relative values when loading ("tonight 20:00", "day-1 19:30",
     "now-5m") and shift old absolute dates by (today - 2026-11-27); tests pin
     the date with an env var set in a `conftest.py`; apply the same in
     `scripts/seed_supabase.py`. Also hide past posts in `compute_rows`.
   - **Deadline rule vs "Tonight, 8 pm" (ask the user):** a meal request must be
     accepted at least 6 h before the event, so after 14:00 neither the demo
     bot nor "accept Luca" works for a meal tonight at 20:00. Options: move the
     seeded meals to tomorrow when loaded after ~13:30 (keeps the rule), or
     relax the rule for last-minute requests (keeps "Tonight").
   - Mockup contradictions: the feed shows "Save me a seat" on Marco's pasta
     night while the chat shows Giulia already accepted (card will say "Open
     the chat", so demo "request" needs another offer); "4.8 from 7 reviews" is
     arithmetically impossible for Sara (34/7 = 4.9).
   - Keep user ids: rename user 1 to Giulia (no diet needs, or Marco's meal gets
     filtered out; check `test_filters`), add Marco, Sara, Anna, Luca, Tom as
     ids 11-15. Marco: 14 hosted meals, 41 guests, 23 reviews (21x5, 2x4).
     Placeholder tiles: `scripts/generate_placeholder_images.py`.
3. **Step 10:** Playwright screenshots (`scripts/screenshot_pages.py`; check
   colour-blind mode too), README (structure table, new dependency,
   migration_003, placeholders, screenshots), CLAUDE.md (design tokens, colour
   meaning), final summary: changes, remaining differences from mockups,
   teammate tasks (run `migration_003_design.sql` in Supabase, replace
   placeholder photos, push), 60-second demo script.
4. **Not yet done anywhere:** `migration_003_design.sql` has never been run
   against a real Supabase project; Supabase mode is untested after these
   changes. Nothing has been pushed to GitHub.

## Commands

```powershell
.venv\Scripts\python.exe -m pytest tests/ -q
```

```powershell
.venv\Scripts\python.exe -m streamlit run app.py
```
