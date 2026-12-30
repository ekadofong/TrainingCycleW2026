# Climbing training — Tom & Erin

## Source of truth
- Plan: `resources/tom_4_week_checklist.xlsx` (Tom), including its mobility.
  Erin's plan is derived from it by `plan/build_plans.py` (same days/gyms as Tom,
  her loads; climbing first, power endurance, route reading; hangboard only
  half crimp — Day 1 max hangs in the warm-up, Day 6 repeaters after routes;
  no open-hand board work, no easy rope volume). Readable versions: `plan/tom_plan.md`, `plan/erin_plan.md`.
- After any plan change: run `python3 plan/build_plans.py` and commit the
  regenerated `docs/plans/*.json` and `plan/*_plan.md`.
- Logs: the Google Sheet the app syncs to (tabs **Log** and **Checkins**). Ask the
  user for the sheet link if you need to read it.

## "What's the plan for today?"
1. Days are a fixed calendar sequence, not weekdays: Day 1 (the sheet's "Monday"
   workout) = Sat Dec 12, 2026; days since start → week = days//7 + 1, day = days%7 + 1.
   Missed days are skipped, never pushed back. (Check the app's ⚙︎ if the start changed.)
   Week 2 (Dec 19–25) is a custom week built by `custom_week2()` in `plan/build_plans.py`:
   rest, power endurance + repeaters, Lift A (heavy), home core/mobility, limit, Lift B (lighter),
   rest. Weeks 3–4 (`rest_of_block()`, rewritten Dec 30 after a holiday break) use the weekly
   rhythm Tue limit, Wed Lift A, Thu home core/mobility, Fri rest, Sat hard-ARC ropes or
   4×4s + repeaters, Sun Lift B, Mon rest. Erin's loads are lighter (fatigue). Rope sessions
   are hard-ARC. The block ends Fri Jan 8.
2. Give that day's session for both climbers from `plan/*_plan.md`: shared
   structure first, then per-climber loads/notes.
3. If logs are available, apply these adjustments per climber and say why:
   - Finger soreness ≥3/10 on 2 consecutive mornings, or any pulley/elbow pain →
     cut finger loading (fewer sets / easier load), consider an early deload.
   - Back symptoms worsened → lighter or omit RDLs; supported core only.
   - Max hangs: add load only when every set was clean (RPE ≤ ~7.5); never to failure.
   - Missed session: don't make it up; continue with the next day.

## App
`docs/` is a static app served by GitHub Pages. No build step. Sync backend:
`apps-script/Code.gs`. Keep it dependency-free.
