# HANDOFF — design/mockup redesign, mid step 1

Written because the previous session hit its usage limit mid-task. A new
Claude session should read this file fully before touching anything else.
No memory of the prior conversation is assumed.

## Task summary

We're reskinning APPetito (an ENSAI-hackathon student food-sharing app) to
match hand-drawn mockups in `design/mockups/` (11 PNGs: logo, welcome,
feed, map, messages, chat, profile x2, offer-home, host-a-meal,
give-away-food). The engine (matching score, CO2 impact, request/chat flow,
demo bot, i18n, Supabase/CSV dual mode) already worked before this prompt
and must NOT be rebroken. This prompt is UI + a handful of new
features/schema fields the mockups imply.

Approved implementation order (from the user):
1. 🟡 **design system + global CSS + header + bottom bar fixes + remove
   sidebar/filters popover + ⚙️ everywhere** — IN PROGRESS, see below.
2. 🟡 welcome screen — the full red/green split is built and looks very
   close to the mockup; **not committed yet** (see "Uncommitted work").
3. ⬜ feed cards + pills + review prompt + moments + FAB
4. ⬜ map with custom clickable pins + bottom card
5. ⬜ messages list + chat restyle (pinned card, quick replies, photos,
   calendar/maps)
6. ⬜ profile (stats, follow, message, photos/reviews tabs)
7. ⬜ Offer home + Host a meal + Give away food forms
8. ⬜ post detail restyle
9. ⬜ seed data aligned to the mockups (Giulia/Marco/Sara/Anna/Luca/Tom)
10. ⬜ tests + Playwright screenshots + doc updates

## Step 1 in detail

| Sub-item | Status | Where |
|---|---|---|
| Design tokens / theme file | ✅ done | `frontend/theme.py` — `COLORS`, `COLORBLIND_COLORS`, `AVATAR_PALETTE`, `FONT_DISPLAY`/`FONT_BODY`, `RADIUS_CARD`/`RADIUS_PILL`, `PHONE_WIDTH`, `active_colors()` |
| Fonts | ✅ done | Google Fonts `@import` for Fredoka (display) + Inter (body), inside `inject_global_css()` |
| Global CSS injection | ✅ done | `frontend/theme.py::inject_global_css()`, called from `app.py` **after** `current_page.run()` |
| Hiding Streamlit chrome | ✅ done | Same function: `#MainMenu`, `footer`, `[data-testid="stToolbar"]`, `[data-testid="stDecoration"]`, `[data-testid="stSidebar*"]` hidden/collapsed |
| Phone-width column | ✅ done, **verified live** | `.block-container { max-width: 440px; margin:0 auto; }` — measured via JS at x=292..732 in a 1024px viewport, correctly centred |
| Header component (back/title/avatar/⚙️) | ✅ built, 🟡 **not wired into every page yet** | `frontend/components/header.py::header(title, back_to=None, user=None, show_settings=True)`. Only wired into `frontend/pages/settings.py` so far. Still needs wiring into: `feed.py`, `map.py`, `messages.py`, `conversation.py`, `profile.py`, `public_profile.py`, `offer.py`, `post_detail.py` — deliberately deferred to those screens' own dedicated steps (3-8) rather than touched twice, **except this is step 1's own stated scope ("⚙️ everywhere"), so the next session should probably wire the header (at least the ⚙️ part) into the remaining pages before or while doing step 2 onward**, not skip it entirely. |
| Bottom bar position fix | ✅ done, **verified live** | `frontend/components/bottom_nav.py` — `.st-key-bottom_nav { max-width: PHONE_WIDTH; left:50%; transform:translateX(-50%); }` (set in `theme.py`, not bottom_nav.py itself) + `.st-key-bottom_nav { position:fixed; bottom:0; ... }` in `bottom_nav.py`'s own `_BASE_CSS`. Measured via JS at the same x=292..732 — lines up with the content column. |
| Safe-area + content padding | 🟡 partial | `.block-container` has `padding-bottom: 6.5rem` (theme.py) so content isn't hidden behind the bar. **`env(safe-area-inset-bottom)` is NOT yet added** to the bar's own bottom padding — bottom_nav.py's `_BASE_CSS` just has a plain `padding: 0.3rem 0.5rem 0.1rem 0.5rem`. TODO. |
| Mode-dependent bar items | ✅ done | `st.session_state["mode"]` is now `"seek"` / `"offer"` / unset (previously a bare `"active"` flag — renamed this session). `bottom_nav.py::render_bottom_nav(mode, current_url_path, user_id)`: `mode=="seek"` → `_SEEK_ITEMS` (Feed/Map/Messages/Profile, green active colour); anything else → `_WELCOME_OFFER_ITEMS` (Messages/Profile only, red active colour when `mode=="offer"`, muted brown otherwise). Active tab is detected via `current_page.url_path` returned by `st.navigation()` in `app.py`, compared against each item's `url_path` — **not** a guess. |
| Sidebar removed + Filters popover + chips | ✅ done, **verified live** | `frontend/filters.py::render_filters()` — no more `with st.sidebar:`; now `with st.popover("🎛️ Filters"):` holding distance/price/diet/timing/sort; `_render_active_chips()` shows a removable chip (click → resets that one filter + `st.rerun()`) for any filter off its wide-open default. Verified: no sidebar DOM anywhere, popover opens, chip removes and resets. `render_filters(default_kind)` also now accepts `kind="both"` (for the future "For you" pill) handled in `compute_rows()`. |
| ⚙️ reachable everywhere | 🟡 partial | The mechanism exists (`header(user=...)` renders the gear) and works where wired (`settings.py` itself doesn't show its own gear, by design — `profile.py` has its own separate `⚙️` button, pre-existing from an earlier prompt, not yet migrated to use `header()`). **Not yet present** on feed/map/messages/conversation/public_profile/offer/post_detail. |

## Every file created or changed this session

New:
- `frontend/theme.py` — design tokens + `inject_global_css()` (see table above)
- `frontend/icons.py` — inline SVG icon set (`icon(name)`) + `bowl_icon()`/`tub_icon()`/`tomato_icon()`
- `frontend/components/avatar.py` — `avatar_html(user, size)`: circular CSS-div with initials on `avatar_color` (cycles `AVATAR_PALETTE` by `user.id` if no `avatar_color` column value), or a real `<img>` via `photos.image_src()` if the user has an uploaded/URL photo (placeholder-generated avatars are NOT treated as "real photos" here, only genuine uploads/URLs — see the `"assets/uploads/"` check in the function)
- `frontend/components/header.py` — `header(title, back_to=None, user=None, show_settings=True)`
- `HANDOFF.md` — this file

Changed:
- `app.py` — `st.Page(..., url_path=...)` added to every page (was relying on auto-derived paths); `current_page = st.navigation([...]); current_page.run()` (was `st.navigation([...]).run()` directly — now the page object is kept so its `url_path` can be read); calls `theme.inject_global_css()` then `render_bottom_nav(mode, current_page.url_path, user_id=...)` (was `render_bottom_nav(mode)` only); `layout="centered"` (was `"wide"`); `page_title`/`page_icon` now from `t("app_name")`/🍅 (was hardcoded "APPetito"/🍲)
- `frontend/components/bottom_nav.py` — full rewrite: items now carry `url_path` for active-detection; `mode` values renamed `"seek"`/`"offer"` (was `"active"`); unread-message dot added (`_unread_total()` sums `queries.get_unread_count()` across all the user's conversations); active colour comes from `theme.active_colors()`
- `frontend/components/user_link.py` — avatar rendering switched from `photos.render_avatar()` (an `st.image`) to `avatar_html()` (circular HTML/CSS) for crisp circles; `avatar_width` param renamed `avatar_size`
- `frontend/photos.py` — added `_data_uri_for_local_file()` (cached) and `image_src()`: a raw `<img src="...">` can't load a local relative path the way `st.image()` can, so local files get base64-embedded; http(s) URLs pass through unchanged
- `frontend/filters.py` — sidebar → popover (see table); `kind="both"` support in `compute_rows()`; sort-option list now built dynamically per kind with a guard that resets `st.session_state["filter_sort_by"]` if the previously-chosen option isn't valid for the new kind (prevents a Streamlit "value not in options" crash when switching food↔meal with a kind-specific sort still selected)
- `frontend/pages/feed.py`, `frontend/pages/map.py` — guard changed from `!= "active"` to `!= "seek"` (Feed/Map are Seek-only now, matching the mockups showing only 2 bottom-bar items on Offer screens)
- `frontend/pages/welcome.py` — **full rewrite**, see "Welcome screen" below
- `frontend/pages/settings.py` — now uses `header()` instead of a manual back-button + `st.title`
- `frontend/pages/home.py` — tagline swapped from `t("tagline")` to `t("logo_tagline")` (the new mockup copy "expiring food, lasting friendship.")
- `frontend/i18n.py` — added `logo_tagline` key (EN/FR/IT); **rewrote** `welcome_seek_title`/`welcome_offer_title`/`welcome_seek_caption`/`welcome_offer_caption` to the mockup's actual copy (was generic "Seek"/"Offer" wording) — all 3 languages
- `requirements.txt` — `streamlit>=1.39.0` → `streamlit==1.67.0` (pinned exactly, per the brief, since the chrome-hiding CSS selectors are version-sensitive); added `streamlit-folium>=0.23.0` (for the upcoming map step; installed and its `st_folium()` return dict confirmed to include `last_object_clicked_tooltip`/`last_object_clicked_popup`, needed for click-to-select pins in step 4)
- `tests/test_app_smoke.py` — `"active"` → `"seek"` renames; `test_profile_gear_icon_opens_settings` now checks `at.markdown` instead of `at.title` (header uses raw HTML, not `st.title`); the two welcome-navigation tests now click by `button.key` (`btn_title_seek`/`btn_title_offer`) instead of `button.label` (labels changed with the new copy)
- `tests/test_demo_bot.py` — `"active"` → `"seek"` rename

Deleted:
- `frontend/theming.py` — folded into `frontend/theme.py::inject_global_css()`

## Welcome screen (step 2, built but not committed)

`frontend/pages/welcome.py` is a full rewrite matching `02-welcome.png`:
full-bleed red top half ("I'll set the table" / Offer, click → `st.session_state["mode"]="offer"` → `offer.py`) and green bottom half ("Save me a seat" / Seek, → `mode="seek"` + `preferred_kind="food"` → `feed.py`), a cream circle with the tomato icon overlapping the boundary, round translucent arrow buttons (← top-left, → bottom-right). The Food/Meal choice that used to live here is **gone** (per the brief: it now happens inside each mode — Feed's pills, not built yet; Offer's two big cards, not built yet). The old "Community impact" block on Welcome was also dropped entirely (the mockup has no room for it and no mockup shows where else it'd go — flagged as an open question, not yet re-homed anywhere).

**Verified live in the browser**, logged in as the demo user:
- Colours, layout, wordmark, captions, tomato circle, arrow buttons all match the mockup closely.
- Clicking the green title navigates to Feed correctly; bottom bar switches from 2 items to 4.
- **One known cosmetic gap**: "Save me a seat" is supposed to be flush right (next to the → arrow) like the mockup, but renders only partially right-shifted, not flush. This took **four rounds of CSS iteration** (see "CSS gotchas" below) and was explicitly left as "close enough" to stop burning time on one word's alignment — if you want to chase it further, start from the computed-style investigation already in the conversation: the `st.container(key="welcome_title_seek")` wrapping the button does not reliably stretch to 100% width even with `width:100% !important` on both the container's own class and its child; the actual fix most likely needs either (a) putting the title button inside an `st.columns` layout (like the arrow already is) so its column, not raw CSS width, forces the sizing, or (b) abandoning the button-as-title trick for this one spot and using `st.markdown` (non-clickable) + relying on the arrow alone as `"at least its arrow"` satisfies the brief's own minimum bar.

## CSS gotchas learned this session (apply these patterns everywhere else)

1. **Streamlit wraps a button's label in `[data-testid="stMarkdownContainer"] > p`.** Setting `font-size`/`color`/`text-align` on the `<button>` itself does NOT reliably cascade to that inner `<p>` — Streamlit's own stylesheet sets font-size on the `p` directly. **Always add a second selector targeting `button p` explicitly**, e.g. `.st-key-foo button p { font-size: 2rem !important; }`. Confirmed via `getComputedStyle` in the browser (button computed 32px, inner `p` still computed 14px until fixed).
2. **A single-widget `st.container(key=...)` does not reliably stretch to 100% of its parent's width** — it appears to size to its content (confirmed: both the container and its child button measured exactly the same content-width, e.g. 215.427px, regardless of `width:100% !important` on container, child, and button). Not fully root-caused; workaround attempts (forcing `display:flex`/`display:block` plus `width:100% !important` at every level) only partially worked. If this blocks something important later, try wrapping in `st.columns([1])` or `use_container_width=True` on the button itself (not tried yet).
3. **Bordered vs non-bordered `st.container(key=...)`** produce different DOM nesting: a bordered one (`border=True`) wraps content in an extra `[data-testid="stVerticalBlockBorderWrapper"] > div` that needs targeting with `.st-key-foo > div`, not `.st-key-foo` directly (used in `theme.py`'s global card styling). A non-bordered one puts the class more directly on the outer div. When in doubt, write the CSS rule twice (both `.st-key-foo` and `.st-key-foo > div`) — redundant but harmless, used throughout `welcome.py`.
4. **`st.navigation([...])` returns the selected `StreamlitPage` object** (keep the return value, don't call `.run()` inline) — it has a stable `.url_path` you can read *after* `.run()` too. This is how `app.py` now tells `bottom_nav.py` which tab is active, instead of guessing.
5. `st_folium()` (installed, not yet used) returns a dict including `last_object_clicked_tooltip` and `last_object_clicked_popup` — confirmed by grepping the installed package source (`.venv/Lib/site-packages/streamlit_folium/__init__.py` line ~347). Plan: put each post's id in its marker's tooltip, read it back from this key.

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
  (migration_003_design.sql NOT created yet -- no schema changes needed
  so far this session; it'll be needed starting around step 6/7 for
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

## Known bugs / TODOs / half-implemented

- **Header not wired into most pages yet** (see Step 1 table) — the biggest remaining gap in "step 1 is truly done". `profile.py` still has its OWN pre-existing `⚙️` button from an earlier prompt (a plain `st.button("⚙️", key="open_settings")` in a 2-column layout), not yet migrated to `header()`. A test (`test_profile_gear_icon_opens_settings`) specifically checks that OLD button still works — don't remove it without updating/removing that test too.
- **`env(safe-area-inset-bottom)` not added** to the bottom bar's own padding (only the content's padding-bottom was handled). Small CSS addition in `bottom_nav.py::_BASE_CSS`.
- **Welcome's "Save me a seat" title isn't flush-right** — cosmetic only, documented above with investigation notes.
- **Community impact block removed from Welcome, not re-homed anywhere.** Ask the user where (if anywhere) they want it back, or leave it dropped — no mockup shows it.
- **No whole-card-clickable overlay anywhere yet** — the brief itself calls this fragile and asks for "a clearly styled button inside the card" instead, which is what Feed cards already do (pre-existing `render_post_card()` with a "View" button) — just confirming this is the intended approach, not a gap.
- `frontend/style.py` still exists alongside the new `frontend/theme.py` — it holds `LOCATIONS`, `DIET_LABEL`, `APP_NAME`/`TAGLINE` (unused now that i18n has its own `app_name`/`tagline` keys — **`style.APP_NAME`/`style.TAGLINE` may now be dead code**, worth checking for remaining references and removing if genuinely unused).
- `supabase/migration_003_design.sql` does **not exist yet** — no schema changes have been made so far this session (steps 1-2 are pure frontend). It'll be needed once steps 6-7 introduce the new `users`/`posts` columns and new tables listed in the brief's section 4.
- Playwright is **not installed**, screenshot script not started (that's step 10).

## Test status

`pytest -q` → **72 passed**, 0 failed, run just before writing this file.
`streamlit run app.py` was last verified to start cleanly and serve HTTP 200
earlier this session (dev server has since been stopped — not currently
running). Manually click-tested in the browser: login → Welcome → Seek →
Feed → Filters popover → chip removal, all working. Welcome → Offer arrow
was NOT re-tested after the very last CSS tweak (only the Seek side was
re-verified) — worth a quick sanity check first thing.

## Exact next actions for the next session

1. Run `pytest -q` and `streamlit run app.py` to re-confirm the baseline (should still be 72 passed / clean start — nothing has changed since this file was written).
2. **Commit the uncommitted welcome.py/i18n.py/home.py/test_app_smoke.py changes** (see `git status` — this session ran out of budget before committing step 2). Suggested message: "Welcome screen redesign (red/green split, mockup 02)".
3. Decide & do: either (a) quickly wire `header()` into the remaining pages now to genuinely close out step 1's "⚙️ everywhere" requirement before moving on, or (b) explicitly tell the user you're deferring it to each page's own step and move to step 3. Recommendation: (a) for just the ⚙️/avatar part (quick, high-value, matches explicit brief wording), defer full header-ification (back-button wording, title styling per-screen) to each screen's dedicated step.
4. Add `env(safe-area-inset-bottom)` to `bottom_nav.py`'s `_BASE_CSS` padding (one-line fix, listed above).
5. Proceed to step 3 (feed cards + pills + review prompt + moments + FAB) per the original brief — this is the next substantial unbuilt piece. Re-read the original brief's "Seek: Feed, `03-save-me-a-seat-feed.png`" section (in this conversation's history, or ask the user to re-paste if unavailable) for the full card spec: coloured top band, bowl/tub icon or photo, owner row, stars, info-icon row, diet/summary tags, full-width CTA, match-% pill, Moments feed items (reviews-as-posts, needs `review_likes` table — not yet created), review-prompt card, floating "+ Review" FAB.
6. Steps 4-10 remain entirely unstarted; follow the original order.

## Commands

```powershell
.venv\Scripts\python.exe -m pytest tests/ -q
.venv\Scripts\python.exe -m streamlit run app.py
```
(Or activate the venv first: `.venv\Scripts\Activate.ps1` then plain `pytest -q` / `streamlit run app.py`.)
