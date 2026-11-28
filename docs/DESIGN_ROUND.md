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

1. **Push to GitHub before 13:00 on Saturday** (nothing has been pushed from this work).
2. If you use Supabase: run `supabase/migration_003_design.sql` in the SQL editor
   (it has **never been run against a real project**, and Supabase mode has not
   been tested since these changes: test it, or present in CSV mode). The mockup
   demo data lives in the CSVs; `scripts/seed_supabase.py` loads it into an
   **empty** project only.
3. Replace the placeholder photos in `assets/placeholders/` (keep the file names).
4. The CO2 values for Parmesan, chili and apple are unsourced estimates: source
   them or say so.
5. On a new computer, create your own `.venv` (see the README).

## 60-second demo script

Restart the app first, then log in. Every step below was run on the demo data.

| Time | Do | Say |
|---|---|---|
| 0:00 | Welcome screen | "Two sides: set the table, or save me a seat." Tap **Save me a seat**. |
| 0:05 | Feed: scroll a little | "Ranked by a match score. Luca's review of Anna's lunch shows up as a Moment." |
| 0:12 | **Map** tab, type **potluck** in the search bar, press Enter, tap the pin | "Pins are approximate: nobody's address is public." |
| 0:20 | Tap the bottom card, point at **Why this match?** | "Every point of the score is explained." |
| 0:26 | **Save me a seat** | The chat opens; wait about 5 s, Hana replies and accepts. "Now the address, map link and calendar appear." |
| 0:36 | **Messages** tab, tap **Marco's avatar** | "14 tables, 41 guests, 18 kg of CO2 saved." |
| 0:43 | **Feed** tab, then the **back** arrow | Back to the welcome screen. |
| 0:46 | **I'll set the table**, press **Accept** next to Luca | "3 of 4 seats taken." |
| 0:52 | **Host a meal**: type a title, tap **+ Eggs**, **Set the table** | "The allergen warning writes itself." |

If the bot doesn't answer, check Settings -> Demo controls.
