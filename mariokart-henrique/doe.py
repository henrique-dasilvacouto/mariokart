"""Design-of-experiments sweep for the planner. Run from the extracted folder.

Usage: python doe.py
Prints every setting sorted by total lap time, with feasibility and the
worst excursion margin. Feasible = all three laps finished and on track.
"""
import csv
import functools
import inspect
import itertools
import sys
from pathlib import Path

import mariokart as mk
from time_optimal_controller import time_optimal_controller

# --- edit the grid for each stage ------------------------------------------
# Keys must be real keyword arguments of time_optimal_controller.
GRID = {
    "a_lat_max": [7.0, 7.5, 8.0, 8.5],
    "a_dec": [5.0, 6.0],
}
FIXED = {"look_ahead": 4.0, "v_top": 20.0, "speed_look": 4.0}
# ----------------------------------------------------------------------------

rows = []
keys = list(GRID)
for vals in itertools.product(*(GRID[k] for k in keys)):
    cfg = dict(zip(keys, vals))
    kw = {**FIXED, **cfg}
    accepted = inspect.signature(time_optimal_controller).parameters
    bad = [k for k in kw if k not in accepted]
    if bad:
        sys.exit(f"unknown controller argument(s): {bad}")
    ctl = functools.partial(time_optimal_controller, **kw)
    laps = [mk.simulate(k, ctl, animate=False) for k in (1, 2, 3)]
    feasible = all(r["finished"] and r["on_track"] for r in laps)
    total = sum(r["lap_time"] for r in laps)
    margin = 4.0 - max(r["max_excursion"] for r in laps)
    rows.append({**cfg, "feasible": feasible, "total_s": round(total, 2),
                 "lap1": round(laps[0]["lap_time"], 2), "lap2": round(laps[1]["lap_time"], 2),
                 "lap3": round(laps[2]["lap_time"], 2), "margin_m": round(margin, 2)})

rows.sort(key=lambda r: (not r["feasible"], r["total_s"]))
output = Path(__file__).with_name("doe_results.csv")
with output.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)
for r in rows:
    print(r)
print(f"wrote {output.name}")
