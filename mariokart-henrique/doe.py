"""Compare braking settings or run the crossed steering and speed pilot."""

import argparse
import csv
from functools import partial
from inspect import signature
from itertools import product
from math import inf, isfinite, prod
from pathlib import Path
from time import perf_counter

import mariokart as mk
from time_optimal_controller import time_optimal_controller

# Single-value factors document the fixed settings in each CSV row.
BRAKING = {
    "look_ahead": [4.0],
    "v_top": [20.0],
    "a_lat_max": [7.0, 7.5, 8.0, 8.5],
    "a_dec": [5.0, 6.0],
}
PILOT = {
    "look_ahead": [1.5, 3.0, 4.0, 5.0, 6.0, 8.0],
    "a_lat_max": [7.0, 8.0, 8.5],
    "v_top": [20.0, inf],
    "a_dec": [6.0],
}
FIXED = {"speed_look": 4.0, "ds": 0.5, "k_delta": 2.0}


def checked(controller):
    """Check the commands before the simulator applies them. Never clip a bad input."""
    def drive(*args, **kwargs):
        steering, acceleration = controller(*args, **kwargs)
        if not isfinite(steering) or abs(steering) > mk.MAX_STEER:
            raise ValueError(f"invalid steering: {steering} rad")
        if not isfinite(acceleration) or not mk.MAX_BRAKE <= acceleration <= mk.MAX_ACCEL:
            raise ValueError(f"invalid acceleration: {acceleration} m/s²")
        return steering, acceleration

    return drive


def evaluate(controller, *, vx_ref=mk.VX_REF):
    """Return all lap diagnostics. An incomplete run cannot earn a total."""
    laps = {}
    margins = []
    excursions = {}
    failures = []
    # Keep the original time allowance even when testing a different constant target.
    for track in (1, 2, 3):
        try:
            timeout = None
            if vx_ref != mk.VX_REF:
                timeout = 3 * mk.load_track(track)["length"] / mk.VX_REF
            result = mk.simulate(track, checked(controller), vx_ref=vx_ref,
                                 max_laps_time=timeout, animate=False)
            elapsed = result["lap_time"]
            excursion = result["max_excursion"]
            if not isfinite(elapsed) or not isfinite(excursion):
                raise ValueError("non-finite lap result")
            excursions[track] = excursion
            margins.append(mk.TRACK_WIDTH - excursion)
            if not result["finished"]:
                failures.append(f"C{track} incomplete")
            else:
                laps[track] = round(elapsed / mk.DT)
            if not result["on_track"] or excursion > mk.TRACK_WIDTH:
                failures.append(f"C{track} off track")
        except Exception as error:
            failures.append(f"C{track} {type(error).__name__}: {error}")

    steps = sum(laps.values()) if len(laps) == 3 else None
    return {
        "feasible": not failures and steps is not None,
        "total_s": steps * mk.DT if steps is not None else None,
        **{f"lap{i}": laps[i] * mk.DT if i in laps else None for i in (1, 2, 3)},
        **{f"excursion{i}_m": excursions.get(i) for i in (1, 2, 3)},
        "margin_m": min(margins) if len(margins) == 3 else None,
        "failure": " | ".join(failures),
    }


def ranking(row):
    return not row["feasible"], row["total_s"] if row["total_s"] is not None else inf


def check_references():
    """Compare every lap and the exact circuits rejected by the simulator."""
    planner = time_optimal_controller
    cases = [
        ("Baseline", mk.baseline_controller, 12, (29.44, 33.82, 33.32), ""),
        ("Starter", mk.time_optimal_controller, 12, (35.04, 36.06, 35.22), ""),
        ("Report v1", planner, 12, (28.86, 31.76, 32.02), ""),
        ("Uncapped", partial(planner, v_top=inf, look_ahead=5),
         12, (28.92, 31.42, 31.86), ""),
        ("6 m preview", partial(planner, look_ahead=6),
         12, (28.84, 31.32, 31.68), "C2 off track | C3 off track"),
        ("12.5 m/s target", mk.baseline_controller, 12.5,
         (29.08, 33.38, 32.94), "C2 off track"),
    ]
    rows = {}
    start = perf_counter()
    for name, controller, target, expected, failure in cases:
        row = evaluate(controller, vx_ref=target)
        times = tuple(row[f"lap{i}"] for i in (1, 2, 3))
        if (times != tuple(round(t / mk.DT) * mk.DT for t in expected)
                or row["failure"] != failure or row["feasible"] != (not failure)):
            raise SystemExit(f"Reference mismatch for {name}: {row}")
        rows[name] = row
        print(f"{name:16} {row['total_s']:.2f} s  {row['margin_m']:+.5f} m  "
              f"{failure or 'valid'}")
    if min(rows, key=lambda name: ranking(rows[name])) != "Uncapped":
        raise SystemExit("Incorrect ranking of reference configurations")
    print(f"Reference checks passed in {perf_counter() - start:.2f} s. No CSV written.")


def sweep(grid, filename):
    unknown = (set(grid) | set(FIXED)) - signature(time_optimal_controller).parameters.keys()
    if unknown:
        raise SystemExit(f"Unknown settings: {sorted(unknown)}")

    count = prod(len(levels) for levels in grid.values())
    print(f"Running {count} configurations ({3 * count} laps)...", flush=True)
    start = perf_counter()
    rows = []
    for values in product(*grid.values()):
        settings = {**FIXED, **dict(zip(grid, values))}
        result = evaluate(partial(time_optimal_controller, **settings))
        rows.append({**settings, **result})

    rows.sort(key=ranking)
    output = Path(__file__).with_name(filename)
    with output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    valid = [row for row in rows if row["feasible"]]
    print(f"{len(valid)}/{count} valid in {perf_counter() - start:.2f} s. Wrote {output.name}.")
    if not valid:
        raise SystemExit("No valid configurations. See the CSV for failure details.")
    best_time = valid[0]["total_s"]
    for row in valid:
        if row["total_s"] != best_time:
            break
        settings = ", ".join(f"{key}={row[key]}" for key in grid)
        print(f"Fastest valid: {best_time:.2f} s, clearance {row['margin_m']:.5f} m")
        print(settings)
        print("Lap times (s):", " / ".join(f"{row[key]:.2f}" for key in ('lap1', 'lap2', 'lap3')))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="verify the reference cases")
    mode.add_argument("--pilot", action="store_true", help="run the 36-setting pilot")
    args = parser.parse_args()
    if args.check:
        check_references()
    elif args.pilot:
        sweep(PILOT, "doe_pilot.csv")
    else:
        sweep(BRAKING, "doe_results.csv")
