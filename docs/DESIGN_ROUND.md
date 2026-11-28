# Design round: summary, team to-dos and demo script

## What changed

- **First page**: logo, two-colour tagline and login form (`design/mockups/00-login.png`),
  with the new tomato also on the welcome screen and as the browser-tab icon. The form is
  visual only: one demo account, no password check, no sign-up.
- **Design system**: tokens in `frontend/theme.py`, SVG icons in `frontend/icons.py`,
  a phone-width column, one header (back, title, avatar, settings gear) and a
  fixed bottom bar. No sidebar: filters sit in a popover with removable chips.
- **Screens** rebuilt from the mockups: welcome, feed (review prompt, category
  pills, offer cards, Moments, "+ Review"), map (SVG pins, search, bottom card),
  messages, chat (pinned event card, quick replies, photos, map link, calendar
  file), profiles (stats, follow, message, photos / reviews), offer home, host a
  meal, give away food, offer details, settings.
- **Data**: review photos and likes, follows, direct messages, several photos per
  post, private address (shown only after acceptance), approximate public
  locations, pick-up windows, three new ingredients, `migration_003_design.sql`.
- **Demo data** follows the mockups, with dates relative to the clock.
- **Fixes**: bottom bar stacking on real phones; pages that stopped early losing
  their style and bar; Settings (colour-blind palette, language, privacy, demo
  bot) resetting after leaving the page; CO2 source notes cut off at a comma;
  offers whose time had passed still listed; an offer with no ingredients being
  treated as safe for any diet.

## Adjustments round (after the design round)

- **Demo account:** Pedro Carrá (Toledo, Erasmus in Rennes). Same offers, chats and stats.
  The mockup images still show the earlier demo name; they are the designer's files.
- **Food match score:** distance, rating and timing only (33% / 27% / 40%); meals unchanged.
- **Back arrow** on Profile and Settings, returning to the previous screen.
- **Simulated payment** card in the chat once accepted; free offers show one line. The demo
  bot does not "confirm" payments: the payer's "paid" is recorded as it is.
- **Real photos** (`assets/photos/`): pasta al forno (Marco, new meal), arancini (Luca, new
  meal, 3 EUR a seat), bigné (Anna, new meal; also the photos of Luca's Moment about her
  Sunday), tomatoes (Noah's offer, updated). No pizza or torta rustica photos were provided.
  **Ingredients were guessed from the photos: the cooks should confirm them (allergens).**
  Check that the team may publish each photo.

## Remaining differences from the mockups

| Where | Difference | Why |
|---|---|---|
| Map | Busier street map, a short credit line | The pale tile style needs an API key; standard tiles are faded instead. The credit is required. |
| Distances | "< 1 km" instead of "0.4 km" | The "approximate distance only" privacy setting is on by default (switch it off in Settings). |
| Feed | Marco's card says "Open the chat" | The chat mockup shows the demo user already accepted. |
| Feed | Tags are Vegan / Lactose free / Nut free | Tags are computed from the ingredients, never typed by hand. |
| Sara | Rated 4.9, not 4.8 | 7 reviews can't average 4.8. |
| Messages | Also Luca and Amara | They are the pending requests on Pedro's own offers. |
| Offer home | "Your tables", "Tomorrow" after 13:30; 0.8 kg CO2 | See "Dates" below; the CO2 figure is computed. |
| Review prompt | Outline stars; comment and "Post review" appear after picking stars; photos in a popover | Native widgets. |
| Chat | Bottom bar stays; camera opens an uploader popover; arrow send button | The written brief asks for the bar; native chat input. |
| Forms | Chips inside the search box, native uploader, Day is a dropdown | Native widgets. |
| Offer home | Food requests also have Accept / decline | Otherwise they could only be answered from the chat. |
| Placeholders | Cards show bowl / tub art | Real uploaded photos replace the art. |

Not done: dark mode was not re-checked visually; many Settings field labels and
filter labels are English only (new screen texts are in EN / FR / IT).

## Dates in the demo data

A meal request must be accepted at least 6 hours before the meal. So the "tonight"
meals are tonight only while the app is loaded **before 13:30**; from 13:30 they
move to **tomorrow**. Dates are fixed when the app starts: **restart the app, or
use Settings -> Demo controls -> Reset demo data, right before presenting.**
If the data was loaded before 13:30 and you present after 14:00, reset it.

## What teammates must do

1. Pull `main` before changing anything. Final push deadline: Saturday 13:00.
2. **Supabase only:** run `supabase/migration_003_design.sql` (if not done yet), then
   `supabase/migration_004_adjustments.sql`. Neither has been run on a real project, and
   Supabase mode is untested: test it, or present in CSV mode. The migrations add columns,
   tables and ingredients only -- they do **not** bring Pedro, the new offers or the photos.
   For those, seed an **empty** project: `schema.sql`, then `scripts/seed_supabase.py`
   (it uploads the dish photos to the public `photos` bucket; if an upload is refused it
   keeps the repository path, which works because the files ship with the app), then
   `after_seed.sql`.
3. Replace the remaining placeholder tiles in `assets/placeholders/` if you have more photos.
4. The CO2 values for parmesan, chili, apple, breadcrumbs, wheat flour, cream and dark
   chocolate are unsourced estimates: source them or say so.
5. On a new computer, create your own `.venv` (see the README).

## 60-second demo script

Restart the app first (see "Dates" above), then press **Log in** (already filled in for Pedro).
The steps were run in an automated browser on the demo data; the timing was not rehearsed.

| Time | Do | Say |
|---|---|---|
| 0:00 | Welcome screen | "Pedro just arrived from Toledo." Tap **Save me a seat**. |
| 0:04 | Feed: scroll to the photo cards | "Real dishes from students, ranked by a match score." |
| 0:11 | **Map** tab, search **arancini**, press Enter, tap the pin | "Pins are approximate: nobody's address is public." |
| 0:18 | Tap the bottom card, point at **Why this match?** | "Every point is explained. For food pick-ups, hobbies and language don't count." |
| 0:24 | **Save me a seat**, wait about 5 s | Luca accepts: address, map link and calendar appear. |
| 0:32 | Scroll to **Payment**, pick **Bank transfer**, **Pay now (demo)** | "A simulated payment: no card details, ever." |
| 0:39 | Tap **Luca** at the top, then the **back** arrow | "He cooks Sicilian: his photos are on his profile." |
| 0:44 | **Feed** tab, then the **back** arrow | Back to the welcome screen. |
| 0:47 | **I'll set the table**, press **Accept** next to Luca | "He wants to join Pedro's pasta night too: 3 of 4 seats taken." |
| 0:52 | **Host a meal**: type a title, tap **+ Eggs**, **Set the table** | "The allergen warning writes itself." |

If the bot doesn't answer, check Settings -> Demo controls.
