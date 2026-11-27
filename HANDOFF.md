# HANDOFF -- design/mockup redesign: all 10 steps done

All steps are committed on `main`: 1-2 design system and welcome, 3 feed,
4 map, 5 messages and chat, 6 profile and settings, 7 offer side, 8 post
detail, 9 demo data, 10 tests, screenshots and docs. **Nothing is pushed.**

Read `CLAUDE.md` (styling and architecture rules), `README.md` and
`docs/DESIGN_ROUND.md` (differences from the mockups, team to-dos, demo
script). Code freeze: Saturday 28 November, 11:00; push by 13:00.

## State

- `pytest -q`: 232 passed.
- `scripts/screenshot_pages.py`: 0 failed checks at 390x844 and 1440x900, plus a
  colour-blind pass. The demo script was run end to end with a temporary script.
- Decision made by the user: keep the 6-hour accept rule; seeded "tonight"
  meals move to tomorrow when the data is loaded from 13:30 on.

## Open items (bug fixes / polish only after the freeze)

- `migration_003_design.sql` never run on a real Supabase project; Supabase mode
  untested since the redesign. `seed_supabase.py` is for an empty project only.
- Dark mode not re-checked visually. Some Settings and filter labels are
  English only.
- Feed distances are measured to the owner's exact position (shown bucketed
  while the privacy setting is on; shown to 0.1 km if it is switched off).
- The community impact block was removed from Welcome and not re-homed.
- Unused leftovers: `style.APP_NAME` / `TAGLINE`, `assets/posts/`,
  `assets/avatars/user_*.png` (still used by the frozen test data).

## This machine

- Python 3.13 and Git were installed with winget (user-approved), `.venv`
  rebuilt; Playwright + Chromium installed for the screenshot script.
- `git` may not be on PATH in an open shell:
  `& "$env:ProgramFiles\Git\cmd\git.exe"`. No global git identity; commits
  passed `-c user.name=... -c user.email=...`.

## Commands

```powershell
.venv\Scripts\python.exe -m pytest tests/ -q
```

```powershell
.venv\Scripts\python.exe -m streamlit run app.py
```

```powershell
.venv\Scripts\python.exe scripts\screenshot_pages.py
```
