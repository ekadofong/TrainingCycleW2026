# Training cycle — winter 2026

Training plans for Tom and Erin, and **Climb Log**, a small phone app to check
off sessions and log loads.

**App:** https://ekadofong.github.io/TrainingCycleW2026/ — open on your phone,
then *Share → Add to Home Screen* (iPhone) or *⋮ → Install app* (Android).

## How it works
- Pick **Tom** or **Erin**; the app opens on today's session. Days run as a
  fixed sequence (Day 1–7, Day 1 = the sheet's Monday workout) from the start
  date; a missed day is skipped, not pushed back.
- **First open each day:** a list of the next 7 days' workouts. Today's is
  pre-selected; anything you've done in the last 7 days is greyed (still
  selectable). Pick one and tap **Start workout**. Choosing a different workout
  is a one-off swap; the rest of the calendar doesn't move. **‹ Change workout**
  at the top of the workout page brings the list back, on any day: go back with
  ‹ to fix or fill in a past day's workout (the list then shows the 7 days from
  that date).
- Tap the circle to check off an exercise, or **✓ All** for a whole block.
- Loaded exercises (hangs, pull-ups, lifts) get one row per set: **− / +**
  change the load by 2.5 lb (negative = assistance), pick RPE, tick the set.
  Last time's load shows greyed in the box; ticking a set uses it if you
  didn't type a new one.
- **Check-in** sliders: fingers, back, fatigue (0–10).
- Works with no signal; syncs to the Google Sheet when back online.
  One-time sync setup: [`apps-script/SETUP.md`](apps-script/SETUP.md).
- ⚙︎ settings: block start date (Day 1 of week 1; default Sat Dec 12, 2026), sync URL, passcode, CSV export.

## Layout
| Path | What |
|---|---|
| `resources/tom_4_week_checklist.xlsx` | **Source of truth** for the plan |
| `resources/original_week1_plan.md` | Original week 1 plan (reference) |
| `resources/mobility_the_seven.md` | Short fixed mobility routine (reference, not in the plan) |
| `plan/build_plans.py` | Builds both climbers' plans from the spreadsheet |
| `plan/tom_plan.md`, `plan/erin_plan.md` | Readable versions of the plans |
| `docs/` | The app (served by GitHub Pages); `docs/plans/*.json` = plan data |
| `apps-script/` | Google Sheet sync backend + setup steps |

## Changing the plan
Edit the spreadsheet (or Erin's rules in `plan/build_plans.py`), then:

```
pip install openpyxl
python3 plan/build_plans.py
```

and commit. Phones pick up the new plan next time the app opens with signal.

## Erin's version
Same days and gyms as Tom so you can train together; different content where
her goals differ (power endurance, route reading, a little half-crimp board
work — she progresses most from climbing; open 3 is already strong):

| Plan day | Tom | Erin |
|---|---|---|
| 1 | Max hangs + limit bouldering + core | Same; 4–5 short half-crimp max hangs (+15 lb start) at the end of the warm-up |
| 2 | Easy ropes | Route reading + onsight attempts — swap belays |
| 3 | Weighted pulling + RDLs | Same session, her loads |
| 4 | Dynamic bouldering | 4×4s; optional dynamic moves with Tom (no hangboard) |
| 5 | Recovery mobility | Same |
| 6 | Easy ropes + repeaters | Route reading + hard routes, then half-crimp repeaters only (1–3 sets) |
| 7 | Rest | Rest |
