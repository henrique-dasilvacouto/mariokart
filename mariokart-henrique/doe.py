"""Compare braking, speed planning, steering and paths across three circuits."""

import argparse
import csv
from functools import partial
from inspect import signature
from itertools import product
from math import inf, isfinite
from pathlib import Path
from time import perf_counter

import numpy as np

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
    # Preserve the initial plan when the selected controller defaults change.
    planner = partial(time_optimal_controller, look_ahead=4.0, v_top=20.0,
                      a_lat_max=8.0, a_dec=6.0, speed_look=4.0, ds=0.5, k_delta=2.0)
    cases = [
        ("Baseline", mk.baseline_controller, 12, (29.44, 33.82, 33.32), ""),
        ("Starter", mk.time_optimal_controller, 12, (35.04, 36.06, 35.22), ""),
        ("4 m preview, 20 m/s cap", planner, 12, (28.86, 31.76, 32.02), ""),
        ("5 m preview, uncapped", partial(planner, v_top=inf, look_ahead=5),
         12, (28.92, 31.42, 31.86), ""),
        ("6 m preview, 20 m/s cap", partial(planner, look_ahead=6),
         12, (28.84, 31.32, 31.68), "C2 off track | C3 off track"),
        ("12.5 m/s target", mk.baseline_controller, 12.5,
         (29.08, 33.38, 32.94), "C2 off track"),
    ]
    rows = {}
    start = perf_counter()
    print(f"{'Reference':23} {'Time (s)':>9} {'Clearance (m)':>14}  Result")
    for name, controller, target, expected, failure in cases:
        row = evaluate(controller, vx_ref=target)
        times = tuple(row[f"lap{i}"] for i in (1, 2, 3))
        if (times != tuple(round(t / mk.DT) * mk.DT for t in expected)
                or row["failure"] != failure or row["feasible"] != (not failure)):
            raise SystemExit(f"Reference mismatch for {name}: {row}")
        rows[name] = row
        print(f"{name:23} {row['total_s']:9.2f} {row['margin_m']:+14.5f}  "
              f"{failure or 'valid'}")
    if min(rows, key=lambda name: ranking(rows[name])) != "5 m preview, uncapped":
        raise SystemExit("Incorrect ranking of reference configurations")
    print(f"Reference checks passed in {perf_counter() - start:.2f} s. No CSV written.")
    return rows


def steering_trials():
    """Match seven fixed distances to seven (straight, bend) pairs per budget."""
    distances = (3, 3.5, 4, 4.5, 5, 5.5, 6)
    pairs = [(d, d) for d in distances]
    pairs.extend([(5, 3), (6, 3), (6, 4), (7, 3), (7, 4), (7, 5), (3, 6)])
    for budget, (straight, bend) in product((7, 7.5, 8, 8.25, 8.5, 9), pairs):
        yield dict(FIXED, a_dec=6, v_top=inf, a_lat_max=budget,
                   straight_m=straight, bend_m=bend, curvature_scale=0.05)


def preview_controller(state, s_progress, s_dist, waypts, *, straight_m,
                       bend_m, curvature_scale, **settings):
    """Blend preview distances using unsigned centreline curvature in 1/m."""
    curvature = mk.curvature_at_s(s_progress, s_dist, waypts)
    preview = bend_m + (straight_m - bend_m) / (1 + curvature / curvature_scale)
    return time_optimal_controller(state, s_progress, s_dist, waypts,
                                   look_ahead=preview, **settings)


def path_trials():
    """Compare each offset with zero under the same four steering plans."""
    plans = [(8, 5, 5), (8, 7, 3), (8.25, 4, 4), (8.25, 6, 4)]
    offsets = (-0.5, -0.25, 0, 0.1, 0.25, 0.5, 1, 1.25, 1.5, 2, 2.5, 3)
    for (budget, straight, bend), offset in product(plans, offsets):
        yield dict(FIXED, a_dec=6, v_top=inf, a_lat_max=budget,
                   straight_m=straight, bend_m=bend, curvature_scale=0.05,
                   offset_m=offset)


def check_path(points):
    """Reject collapsed edges and intersections of non-neighbouring segments."""
    edges = np.diff(points, axis=0)
    lengths = np.linalg.norm(edges, axis=1)
    if not np.all(np.isfinite(lengths) & (lengths > 1e-9)):
        raise ValueError("invalid path segment")
    # Only test pairs whose bounding boxes overlap on both axes.
    low = np.minimum(points[:-1], points[1:])
    high = np.maximum(points[:-1], points[1:])
    overlap = low[:, 0, None] <= high[:, 0]
    overlap &= low[:, 1, None] <= high[:, 1]
    i, j = np.where(np.triu(overlap & overlap.T, 2))

    def straddles(u, v):
        dx, dy = edges[u]
        sides = (points[v:v + 2] - points[u]) @ np.array([-dy, dx])
        return sides[0] * sides[1] <= 0

    for a, b in zip(i, j):
        if a == 0 and b == len(edges) - 1:
            continue
        if straddles(a, b) and straddles(b, a):
            raise ValueError("self-intersecting path")
    return np.r_[0.0, np.cumsum(lengths)]


def offset_path(s_dist, waypts, offset_m):
    """Blend local and broad signed curvature around a closed lap."""
    if offset_m == 0:
        return s_dist, waypts
    if abs(offset_m) > mk.TRACK_WIDTH:
        raise ValueError("offset exceeds track width")
    # Exclude the repeated endpoint when wrapping the nearly uniform samples.
    points = waypts[:-1]
    edges = np.diff(waypts, axis=0)
    previous = np.roll(edges, 1, axis=0)
    tangent = previous + edges
    normal = np.column_stack((-tangent[:, 1], tangent[:, 0]))
    normal /= np.linalg.norm(tangent, axis=1)[:, None]
    turn = mk.angle_wrap(np.arctan2(edges[:, 1], edges[:, 0])
                         - np.arctan2(previous[:, 1], previous[:, 0]))
    curvature = 2 * turn / np.linalg.norm(tangent, axis=1)

    def smooth(width):
        radius = int(np.ceil(3 * width * len(points) / s_dist[-1]))
        distance = np.arange(-radius, radius + 1) * s_dist[-1] / len(points)
        weights = np.exp(-0.5 * (distance / width) ** 2)
        return np.convolve(np.pad(curvature, radius, mode="wrap"),
                           weights / weights.sum(), mode="valid")

    # Positive amplitude aims inside a curvature peak and outside on its flanks.
    shift = offset_m * np.tanh((smooth(4) - smooth(12)) / 0.02)
    line = points + shift[:, None] * normal
    line = np.vstack((line, line[0]))
    return check_path(line), line


def path_controller(state, s_progress, s_dist, waypts, *, offset_m, straight_m,
                    bend_m, curvature_scale, **settings):
    """Use candidate arc length for planning only. Scoring stays on the course."""
    cache = getattr(path_controller, "_path", None)
    if cache is None or cache[0] is not s_dist or cache[1] is not waypts or cache[2] != offset_m:
        cache = (s_dist, waypts, offset_m, *offset_path(s_dist, waypts, offset_m))
        path_controller._path = cache
    distances, points = cache[3:]
    progress = np.interp(s_progress, s_dist, distances)
    return preview_controller(state, progress, distances, points, straight_m=straight_m,
                              bend_m=bend_m, curvature_scale=curvature_scale, **settings)


def combinations(grid):
    for values in product(*grid.values()):
        yield {**FIXED, **dict(zip(grid, values))}


def sweep(trials, filename, controller=time_optimal_controller):
    trials = list(trials)
    allowed = set(signature(time_optimal_controller).parameters)
    allowed.update(signature(controller).parameters)
    count = len(trials)
    print(f"Running {count} configurations ({3 * count} laps)...", flush=True)
    start = perf_counter()
    rows = []
    for settings in trials:
        unknown = settings.keys() - allowed
        if unknown:
            raise SystemExit(f"Unknown settings: {sorted(unknown)}")
        result = evaluate(partial(controller, **settings))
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
    winners = {}
    if controller in (preview_controller, path_controller):
        for label, fixed in (("Fixed", True), ("Adaptive", False)):
            group = [r for r in valid if (r["straight_m"] == r["bend_m"]) == fixed]
            print(f"{label}: {len(group)} valid")
            print_best(group, trials[0])
            if group:
                winners[label] = group[0]
    else:
        print_best(valid, trials[0])
        winners["Best"] = valid[0]
    return winners


def print_best(valid, keys):
    """Show all ties in a time-sorted group of feasible trials."""
    if not valid:
        return
    best_time = valid[0]["total_s"]
    for row in valid:
        if row["total_s"] != best_time:
            break
        settings = ", ".join(f"{key}={row[key]}" for key in keys)
        print(f"Fastest valid: {best_time:.2f} s, clearance {row['margin_m']:.5f} m")
        print(settings)
        print("Lap times (s):", " / ".join(f"{row[key]:.2f}" for key in ('lap1', 'lap2', 'lap3')))


def run_all():
    """Replay the experiments in order and compare measured three-lap totals."""
    start = perf_counter()
    print("\n--check    Can we reproduce the reference cases?")
    references = check_references()
    baseline = references["Baseline"]["total_s"]
    summary = {name: references[name] for name in ("Baseline", "4 m preview, 20 m/s cap")}
    for name, (question, run) in EXPERIMENTS.items():
        print(f"\n--{name}    {question}")
        for label, winner in run().items():
            summary[f"{name} / {label}"] = winner

    print("\nThree-circuit results (first listed setting per tie)")
    print(f"{'Stage':<23} {'Time (s)':>9} {'Clearance (m)':>14} {'Saved vs baseline':>18}")
    for label, row in summary.items():
        elapsed = row["total_s"]
        saving = (baseline - elapsed) / baseline
        print(f"{label:<23} {elapsed:9.2f} {row['margin_m']:14.5f} {saving:18.2%}")
    print(f"Completed in {perf_counter() - start:.2f} s.")


EXPERIMENTS = {
    "braking": (
        "How do braking and lateral acceleration budgets affect lap time?",
        lambda: sweep(combinations(BRAKING), "doe_results.csv"),
    ),
    "pilot": (
        "How do steering preview and the speed ceiling interact?",
        lambda: sweep(combinations(PILOT), "doe_pilot.csv"),
    ),
    "steering": (
        "Can curvature-based preview beat a fixed distance?",
        lambda: sweep(steering_trials(), "doe_steering.csv", preview_controller),
    ),
    "path": (
        "Can an offset planning line beat the centreline at matched settings?",
        lambda: sweep(path_trials(), "doe_path.csv", path_controller),
    ),
}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_const", dest="run", const=check_references,
                      help="verify the reference cases")
    for name, (question, run) in EXPERIMENTS.items():
        mode.add_argument(f"--{name}", action="store_const", dest="run", const=run,
                          help=question)
    mode.add_argument("--all", action="store_const", dest="run", const=run_all,
                      help="verify references and run every experiment in order")
    parser.set_defaults(run=EXPERIMENTS["braking"][1])
    parser.parse_args().run()
