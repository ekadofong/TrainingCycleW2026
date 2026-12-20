"""Build the app's plan files from Tom's spreadsheet.

Source of truth: resources/tom_4_week_checklist.xlsx (including its mobility).

Erin's plan is derived from Tom's: same days and same gyms so the two can train
together, with her own loads and an emphasis on finger strength, power endurance
and route reading (no easy/ARC rope volume).

Run:  python3 plan/build_plans.py
Writes: docs/plans/tom.json, docs/plans/erin.json, plan/erin_plan.md, plan/tom_plan.md
"""

import json
import re
import warnings
from pathlib import Path

import openpyxl

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parent.parent
XLSX = ROOT / "resources" / "tom_4_week_checklist.xlsx"
OUT = ROOT / "docs" / "plans"
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:48]


def parse_sets(block, rx):
    """Number of set rows to log: for fingerboard/strength items with 'N ×' prescriptions."""
    if block not in ("Fingerboard", "Strength"):
        return None
    m = re.match(r"\s*(\d+)(?:\s*[–-]\s*(\d+))?\s*×", rx or "")
    if not m:
        return None
    return int(m.group(2) or m.group(1))


def read_tom():
    wb = openpyxl.load_workbook(XLSX)
    weeks = []
    for w in range(1, 5):
        ws = wb[f"Week {w}"]
        title = ws["A1"].value.split("|")[-1].strip().title()
        days = []
        cur = None
        for row in ws.iter_rows(min_row=8, values_only=True):
            check, day, block, ex, rx, _a, _b, _c, notes, typ = row[:10]
            if block == "DAY SUMMARY":
                cur = {"day": day.title(), "summary": ex, "items": []}
                days.append(cur)
                continue
            if check != "☐" or cur is None:
                continue
            cur["items"].append({
                "block": block,
                "name": ex,
                "rx": rx,
                "notes": re.sub(r"(?i)log (individual sets on HANGBOARD tab|set-by-set in HANGBOARD);?\s*", "", notes or ""),
                "optional": typ == "Optional",
                "sets": parse_sets(block, rx),
                "key": slug(ex),
            })
        weeks.append({"week": w, "title": title, "note": "", "days": days})
    return weeks


# ---------------------------------------------------------------- Erin

def item(block, name, rx, notes="", optional=False, sets=None, key=None):
    return {"block": block, "name": name, "rx": rx, "notes": notes,
            "optional": optional, "sets": sets, "key": key or slug(name)}


READING = item(
    "Route reading", "Read & predict before each route",
    "2–3 min from the ground: clips, rests, crux hand/foot sequence",
    "After the route, rate how much of the read was right (0–10) in notes")

ERIN = {
    # Half crimp is her weak grip; open 3 is already strong, so no open-hand board work.
    "max_hangs_15": {
        1: ("4 × 5 s at +15 lb (trial), RPE 8", 4),
        2: ("4 × 5 s near +15 lb; repeat clean work", 4),
        3: ("5 × 5 s; +15 lb or +2.5 lb IF recovered", 5),
        4: ("3 × 5 s; easier load / RPE 7", 3),
    },
    "repeaters_half_crimp": {
        1: ("2 × 6 reps at 10 s ON / 5 s OFF", 2),
        2: ("3 × 6 reps at 10 s ON / 5 s OFF", 3),
        3: ("3 × 6 reps at 10 s ON / 5 s OFF", 3),
        4: ("1 × 6 reps, easier effort", 1),
    },
    "four_by_four": {
        1: "3 sets", 2: "4 sets", 3: "4 sets, 1 grade harder", 4: "2 sets, easy",
    },
    "onsight": {
        1: "3 routes near max onsight grade",
        2: "4 routes near max onsight grade",
        3: "4 routes; 1 at or above max onsight",
        4: "2 routes, 1–2 grades easier",
    },
    "hard_routes": {
        1: "3 hard routes, RPE 8; 8–10 min rest",
        2: "4 hard routes, RPE 8; 8–10 min rest",
        3: "2 pairs: 2 hard routes back to back (1–2 min between), 8–10 min between pairs",
        4: "2 moderate routes",
    },
    "pullups": {
        1: ("4 × 4 @ trial load, RPE 7–8 (start at bodyweight)", 4),
        2: ("4 × 5 @ week 1 load if clean", 4),
        3: ("4 × 4–5; +2.5–5 lb only if ready", 4),
        4: ("2 × 4 light, RPE 6–7", 2),
    },
}


def erin_from_tom(tom_weeks):
    weeks = json.loads(json.dumps(tom_weeks))
    for wk in weeks:
        w = wk["week"]
        wk["note"] = ("Same days/gyms as Tom. Emphasis: climbing first; short half-crimp board work "
                      "(Day 1 max hangs at the end of the warm-up, Day 6 repeaters after routes). "
                      "Power endurance: Day 4 4×4s, Day 6 routes. Route reading: Days 2 and 6. "
                      "If finger soreness ≥3/10, Tue becomes reading + 2 moderate routes.")
        for d in wk["days"]:
            items = d["items"]
            if d["day"] == "Monday":
                for i in items:
                    if i["key"].startswith("max-hangs"):
                        i["rx"], i["sets"] = ERIN["max_hangs_15"][w]
                        i["notes"] = ("Last part of the warm-up, straight into limit bouldering. "
                                      "~10 min total; no failure")
            elif d["day"] == "Tuesday":
                d["summary"] = "Route reading + onsight attempts (share the rope with Tom)"
                out = []
                for i in items:
                    if i["block"] == "Ropes":
                        out.append(dict(READING))
                        out.append(item("Ropes", "Onsight / flash attempts", ERIN["onsight"][w],
                                        "8–10 min rest; climb while Tom rests — swap belays"))
                    else:
                        out.append(i)
                d["items"] = out
            elif d["day"] == "Wednesday":
                for i in items:
                    if i["key"].startswith("weighted-pull-ups"):
                        i["rx"], i["sets"] = ERIN["pullups"][w]
            elif d["day"] == "Thursday":
                d["summary"] = "4×4s (power endurance)"
                warm = [i for i in items if i["block"] == "Warm-up"]
                mobility = [i for i in items if i["block"].startswith("Mobility")]
                d["items"] = warm + [
                    item("Climbing", "4×4s — boulders 3–4 grades below max", ERIN["four_by_four"][w],
                         "Use Tom's warm-up/dynamic problems where grades overlap; stop on ≥2 falls in a set"),
                    item("Climbing", "Dynamic moves with Tom", "A few deadpoints / coordination attempts",
                         "Only if fresh after 4×4s", optional=True),
                ] + mobility
            elif d["day"] == "Saturday":
                d["summary"] = "Route reading + hard routes + 10:5 repeaters"
                out = []
                for i in items:
                    if i["block"] == "Ropes":
                        out.append(dict(READING))
                        out.append(item("Ropes", "Hard routes (route power endurance)", ERIN["hard_routes"][w],
                                        "Alternate with Tom's easy routes — one climbs, the other belays"))
                    elif i["block"] == "Technique":
                        continue
                    elif i["key"].startswith("repeaters-small"):
                        i["rx"], i["sets"] = ERIN["repeaters_half_crimp"][w]
                        i["notes"] = ("After the routes, never before limit bouldering. Start ≈ −35 lb "
                                      "assistance; calibrate to RPE 6–7; 4–5 min between sets; no failure")
                        out.append(i)
                    elif i["key"].startswith("repeaters-medium"):
                        continue  # open 3 is already strong
                    else:
                        out.append(i)
                d["items"] = out
    return weeks


# ------------------------------------------------ Week 2 custom schedule
# Agreed Dec 19: home repeaters/core/mobility today (gym is 20 min away), heavy lift Sun,
# power endurance Mon, rest Tue, limit Wed, lighter lift Thu, Christmas rest Fri.
# Built from each climber's own sheet Week 2 days; doses stay the sheet's unless noted.

def _pick(day, pred):
    return [json.loads(json.dumps(i)) for i in day["items"] if pred(i)]


def _strength(src, who, one_arm):
    drop = ("hammer-curls", "bird-dogs") + (() if one_arm else ("assisted-deep-one-arm",))
    out = _pick(src, lambda i: not i["key"].startswith(drop))
    for i in out:
        k = i["key"]
        if k.startswith("face-pulls"):
            i["notes"] = "Do these in the pull-up rests" + ("; lighter than last week (20 lb was RPE 10)" if who == "Erin" else "")
        elif k.startswith("assisted-deep-one-arm"):
            i["notes"] = ("More assistance than last week (it was RPE 9.5–10): aim for RPE 8. " if who == "Tom" else "") + (i["notes"] or "")
        elif k.startswith("chest-supported-rows") and who == "Erin":
            i["name"] = "Single-arm dumbbell rows"
            i["key"] = "single-arm-dumbbell-rows"
            i["notes"] = "Instead of chest-supported rows (that bench was too short). Last week 30 lb"
        elif k.startswith("resisted-high-knee") and who == "Erin":
            i["notes"] = "Lighter band than last week, so you can hold each rep 2 s at the top"
    return out


def custom_week2(weeks, who):
    wk = weeks[1]
    src = wk["days"]
    mon, wed, thu, fri, sat, sun = src[0], src[2], src[3], src[4], src[5], src[6]
    is_ = lambda *ks: (lambda i: i["key"].startswith(ks))

    # Revised Dec 20 (they rested Sat 19): PE + repeaters Sun, Lift A Mon, home core/mobility Tue.
    reps = _pick(sat, is_("repeaters"))
    for i in reps:
        i["rx"], i["sets"] = "2 × 6 reps at 10 s ON / 5 s OFF", 2
        i["notes"] = ("After the routes / 4×4s, 4–5 min between sets. Skip if finger soreness ≥3/10. " +
                      (("≈ +25 lb of kettlebells on a harness or loading belt" if "half" in i["key"] else
                        "Set its own load, separate from the half crimp: kettlebells on a belt")
                       + "; adjust so the last rep is RPE 6–7"
                       if who == "Tom" else
                       "≈ 35 lb off: feet on a chair with a bathroom scale under them reading ~35 lb, "
                       "or a pulley with a 30–35 lb kettlebell. Last rep RPE 6–7"))
    core = _pick(mon, lambda i: i["block"] == "Core")
    for i in core:
        if i["key"].startswith("elevated-l-sit"):
            i["notes"] = "Hands on two chairs or stacked books"
    mob = (_pick(fri, is_("supported-90-90-switches")) + _pick(mon, is_("supported-cossack-squats")) +
           _pick(fri, is_("supported-high-step-holds", "hip-flexor-stretch")))
    for i in mob:
        i["block"] = "Mobility · 10–15 min"
    home = {"day": "Home", "id": "w2-home", "summary": "Home: core + mobility (no fingers)",
            "items": json.loads(json.dumps(core)) + mob}

    lift_a = {"day": "Lift A", "id": "w2-lift-a", "summary": "Lift A — heavy (incl. one-arm work)",
              "items": _strength(wed, who, one_arm=True)}
    lift_core = json.loads(json.dumps(core))
    for i in lift_core:
        i["notes"] = "Do in the RDL rests"
    n_mob = sum(1 for i in lift_a["items"] if i["block"].startswith("Mobility"))
    lift_a["items"][len(lift_a["items"]) - n_mob:len(lift_a["items"]) - n_mob] = lift_core
    lift_b = {"day": "Lift B", "id": "w2-lift-b", "summary": "Lift B — lighter (no one-arm work)",
              "items": _strength(wed, who, one_arm=False)}
    for i in lift_b["items"]:
        if i["key"].startswith("weighted-pull-ups"):
            i["rx"], i["sets"] = re.sub(r"^\s*\d+\s*×", "3 ×", i["rx"]), 3
            i["notes"] = "One set fewer: the day after limit bouldering. " + (i["notes"] or "")

    warm = _pick(thu, lambda i: i["block"] == "Warm-up")
    if who == "Tom":
        ropes = [item("Ropes", "Option A — hard routes", "4 routes at 5.12c–13a, hard but sendable",
                      "15–20 min rest between routes. Ropes if you can get on them", optional=True)]
    else:
        ropes = [dict(READING), item("Ropes", "Option A — onsight / hard routes", "4 routes near max onsight",
                                     "8–10 min rest; swap belays with Tom", optional=True)]
    pe = {"day": "Power endurance", "id": "w2-pe", "summary": "Power endurance (ropes or 4×4s) + 10:5 repeaters",
          "items": warm + ropes + [
              item("Climbing", "Option B — 4×4s on the board",
                   "4 sets × 4 problems (V5–V6); 4 min between sets",
                   "Stop a set at ≥2 falls rather than grinding — Wed is limit day", optional=True),
          ] + reps + _pick(sat, lambda i: i["block"].startswith("Mobility"))}

    limit = json.loads(json.dumps(mon))
    limit.update(id="w2-limit", summary="Fingers / limit bouldering")
    for i in limit["items"]:
        if i["key"].startswith("max-hangs"):
            if who == "Tom":
                i["rx"], i["sets"] = "4 × 5 s", 4
                i["notes"] = "End of the warm-up. No added load if finger soreness is still ≥3/10"
            else:
                i["rx"], i["sets"] = "4 × 5 s at +25 lb, RPE 8", 4
                i["notes"] = "End of the warm-up, straight into limit bouldering. Stop the hangs if a set hits RPE 9"
        elif i["key"] == "limit-bouldering":
            i["notes"] = ("≈15 hard attempts. " + ("Include 1–2 dynamic / coordination problems. " if who == "Tom" else "")
                          + (i["notes"] or ""))
        elif i["block"] == "Core":
            i["notes"] = "Do in the hang rests"

    rest = lambda d, s: dict(json.loads(json.dumps(sun)), day=d, id="w2-rest-" + d, summary=s)
    wk["days"] = [rest("sat", "Rest"), pe, lift_a, home, limit, lift_b, rest("fri", "Rest (Christmas)")]
    wk["note"] = ("This week only (Dec 19–25): rest Sat, power endurance + repeaters Sun, heavy lift Mon, "
                  "home core + mobility Tue, limit Wed, lighter lift Thu, rest Fri.")
    return weeks


def to_md(name, weeks):
    lines = [f"# {name} — 4-week plan", "",
             "Generated by `plan/build_plans.py` from `resources/tom_4_week_checklist.xlsx`. "
             "Days are a fixed 7-day sequence: Day 1 = the sheet's Monday, starting Sat Dec 12, 2026. "
             "", ""]
    for wk in weeks:
        lines += [f"## Week {wk['week']} — {wk['title']}", ""]
        if wk["note"]:
            lines += [f"_{wk['note']}_", ""]
        for n, d in enumerate(wk["days"], 1):
            lines += [f"### Day {n} — {d['summary']}", ""]
            for i in d["items"]:
                opt = " *(optional)*" if i["optional"] else ""
                note = f" — {i['notes']}" if i["notes"] else ""
                lines.append(f"- **{i['name']}**{opt}: {i['rx']}{note}")
            lines.append("")
    return "\n".join(lines)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    tom = read_tom()
    erin = custom_week2(erin_from_tom(tom), "Erin")
    tom = custom_week2(tom, "Tom")
    for name, weeks in (("Tom", tom), ("Erin", erin)):
        data = {"climber": name, "source": XLSX.name, "weeks": weeks}
        (OUT / f"{name.lower()}.json").write_text(json.dumps(data, indent=1, ensure_ascii=False))
        (ROOT / "plan" / f"{name.lower()}_plan.md").write_text(to_md(name, weeks))
    print("wrote", sorted(p.name for p in OUT.iterdir()))


if __name__ == "__main__":
    main()
