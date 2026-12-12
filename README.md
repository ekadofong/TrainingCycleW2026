# Training cycle — winter 2026

Training plans for Tom and Erin, and **Climb Log**, a small phone app to check
off sessions and log loads.

**App:** https://ekadofong.github.io/TrainingCycleW2026/ — open on your phone,
then *Share → Add to Home Screen* (iPhone) or *⋮ → Install app* (Android).

## How it works
- Pick **Tom** or **Erin**; the app opens on today's session.
- Tap the circle to check off an exercise, or **✓ All** for a whole block.
- Loaded exercises (hangs, pull-ups, lifts) get one row per set: **− / +**
  change the load by 2.5 lb (negative = assistance), pick RPE, tick the set.
  Last time's load shows greyed in the box; ticking a set uses it if you
  didn't type a new one.
- **Check-in** sliders: fingers, back, fatigue (0–10).
- Works with no signal; syncs to the Google Sheet when back online.
  One-time sync setup: [`apps-script/SETUP.md`](apps-script/SETUP.md).
- ⚙︎ settings: block start date (first day of week 1; default Sat Dec 12, 2026), sync URL, passcode, CSV export.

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
her goals differ (finger strength, power endurance, route reading; no easy
rope volume):

| Day | Tom | Erin |
|---|---|---|
| Mon | Max hangs + limit bouldering + core | Same, her loads (+15 lb start) |
| Tue | Easy ropes | Route reading + onsight attempts — swap belays |
| Wed | Weighted pulling + RDLs | Same session, her loads |
| Thu | Dynamic bouldering | Open-hand max hangs (20 mm) + 4×4s; optional dynamic moves with Tom |
| Fri | Recovery mobility | Same |
| Sat | Easy ropes + repeaters | Route reading + hard routes, then repeaters together |
| Sun | Rest | Rest |
