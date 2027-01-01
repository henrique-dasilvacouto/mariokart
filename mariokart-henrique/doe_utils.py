"""Simulation, geometry and result handling shared by the DOE experiments."""

import csv
import logging
from functools import partial
from inspect import signature
from itertools import product
from math import inf, isfinite
from pathlib import Path
from textwrap import fill
from time import perf_counter

import numpy as np

import mariokart as mk
from time_optimal_controller import time_optimal_controller


# Individual runs show tables. The combined replay keeps the findings.
detail = logging.getLogger("doe").info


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


def evaluate(controller, *, vx_ref=mk.VX_REF, feedback_factory=None):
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
            # New integral and derivative state for each independent lap.
            policy = controller
            if feedback_factory is not None:
                policy = partial(controller, speed_feedback=feedback_factory())
            result = mk.simulate(track, checked(policy), vx_ref=vx_ref,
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
        except (ValueError, FloatingPointError) as error:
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
    detail(f"{'Reference':23} {'Time (s)':>9} {'Clearance (cm)':>14}  Result")
    for name, controller, target, expected, failure in cases:
        row = evaluate(controller, vx_ref=target)
        times = tuple(row[f"lap{i}"] for i in (1, 2, 3))
        if (times != tuple(round(t / mk.DT) * mk.DT for t in expected)
                or row["failure"] != failure or row["feasible"] != (not failure)):
            raise SystemExit(f"Reference mismatch for {name}: {row}")
        rows[name] = row
        detail(f"{name:23} {row['total_s']:9.2f} {100 * row['margin_m']:+14.3f}  "
              f"{failure or 'valid'}")
    if min(rows, key=lambda name: ranking(rows[name])) != "5 m preview, uncapped":
        raise SystemExit("Incorrect ranking of reference configurations")
    print(f"Reference checks passed in {perf_counter() - start:.2f} s. No CSV written.")
    return rows


def preview_controller(state, s_progress, s_dist, waypts, *, straight_m,
                       bend_m, curvature_scale, **settings):
    """Blend preview distances using unsigned centreline curvature in 1/m."""
    curvature = mk.curvature_at_s(s_progress, s_dist, waypts)
    preview = bend_m + (straight_m - bend_m) / (1 + curvature / curvature_scale)
    return time_optimal_controller(state, s_progress, s_dist, waypts,
                                   look_ahead=preview, **settings)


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


def combinations(fixed, **grid):
    """Cross the supplied levels while preserving the order of the CSV columns."""
    for values in product(*grid.values()):
        yield {**fixed, **dict(zip(grid, values))}


def steering_trials(fixed, plans, *, curvature_scale, offsets=None):
    """Expand (budget, straight preview, bend preview) triples into settings."""
    for budget, straight, bend in plans:
        settings = dict(fixed, a_lat_max=budget, straight_m=straight, bend_m=bend,
                        curvature_scale=curvature_scale)
        if offsets is None:
            yield settings
        else:
            for offset in offsets:
                yield dict(settings, offset_m=offset)


def save_results(rows, filename, start):
    """Write all trials, including failures, and return feasible rows in time order."""
    count = len(rows)
    rows.sort(key=ranking)
    directory = Path(__file__).resolve().parent / "output-experiments"
    directory.mkdir(exist_ok=True)
    output = directory / filename
    with output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    valid = [row for row in rows if row["feasible"]]
    print(f"{len(valid)} of {count} valid  |  {perf_counter() - start:.2f} s  |  {directory.name}/{output.name}")
    if not valid:
        raise SystemExit("No valid configurations. See the CSV for failure details.")
    return valid


def speed_feedback(kp, ki, kd, filter_time, trace):
    """Return one lap's speed law with conditional integration and filtered D."""
    integral = 0.0
    previous_speed = None
    rate = 0.0
    alpha = mk.DT / (filter_time + mk.DT)

    def command(error, speed):
        nonlocal integral, previous_speed, rate
        # Differentiate measured speed to avoid spikes when the reference changes.
        if previous_speed is not None:
            rate += alpha * ((speed - previous_speed) / mk.DT - rate)
        previous_speed = speed
        output = kp * error + integral - kd * rate

        trace.append((error, output <= mk.MAX_BRAKE or output >= mk.MAX_ACCEL))

        # Suspend integration only when it would drive saturation further.
        if not ((output >= mk.MAX_ACCEL and error > 0) or
                (output <= mk.MAX_BRAKE and error < 0)):
            integral += ki * error * mk.DT
        return output

    return command


def feedback_sweep(plan, trials):
    """Replay the same path for each speed law, retaining matched comparisons."""
    start = perf_counter()
    detail(f"Running {len(trials)} configurations ({3 * len(trials)} laps)...")
    policy = partial(path_controller, **plan)
    rows = []
    for trial in trials:
        trace = []
        factory = partial(speed_feedback, trial["kp"], trial["ki"], trial["kd"],
                          trial["filter_s"], trace)
        result = evaluate(policy, feedback_factory=factory)
        # Pool samples across the three laps for diagnostics only.
        if trace:
            errors, saturated = np.asarray(trace).T
            result["speed_mae_mps"] = np.mean(np.abs(errors))
            result["saturated_pct"] = 100 * np.mean(saturated)
        else:
            result.update(speed_mae_mps=None, saturated_pct=None)
        rows.append({**plan, **trial, **result})
    return save_results(rows, "experiment_9.csv", start)


def sweep(trials, filename, controller=time_optimal_controller, *, compact=False):
    trials = list(trials)
    allowed = set(signature(time_optimal_controller).parameters)
    allowed.update(signature(controller).parameters)
    count = len(trials)
    detail(f"Running {count} configurations ({3 * count} laps)...")
    start = perf_counter()
    rows = []
    for settings in trials:
        unknown = settings.keys() - allowed
        if unknown:
            raise SystemExit(f"Unknown settings: {sorted(unknown)}")
        result = evaluate(partial(controller, **settings))
        rows.append({**settings, **result})

    valid = save_results(rows, filename, start)
    if controller is time_optimal_controller:
        print_best(valid)
        return {"Best": valid[0]}, valid

    if compact:
        detail("\nPreview    Valid  Time (s)  Margin (cm)  Offset (m)  Budget (m/s²)  Kδ  Kv")
    winners = {}
    for label, fixed in (("Fixed", True), ("Adaptive", False)):
        if not any((r["straight_m"] == r["bend_m"]) == fixed for r in rows):
            continue
        group = [r for r in valid if (r["straight_m"] == r["bend_m"]) == fixed]
        if compact:
            print_comparison(group, label)
        else:
            print_best(group, label)
        if group:
            winners[label] = group[0]
    return winners, valid


def preview_sweep(trials):
    """Count steering saturation independently of track feasibility."""
    start = perf_counter()
    detail(f"Running {len(trials)} configurations ({3 * len(trials)} laps)...")
    rows = []
    for settings in trials:
        turns = []

        def drive(*args, **kwargs):
            steering, acceleration = path_controller(*args, **settings, **kwargs)
            turns.append(abs(steering) == mk.MAX_STEER)
            return steering, acceleration

        result = evaluate(drive)
        rows.append({**settings, **result, "steer_limit_pct": 100 * np.mean(turns)})
    return save_results(rows, "experiment_10.csv", start)


def print_feedback_results(valid):
    """Report each family's fastest feasible runs, including ties."""
    detail("\nLaw    Valid   Time (s)   Margin (cm)      Kp      Ki      Kd")
    winners = {}
    for law in ("P", "PI", "PID"):
        group = [r for r in valid if r["law"] == law]
        if not group:
            detail(f"{law:<4}       0")
            continue
        winners[law] = group[0]
        for row in group:
            if row["total_s"] != group[0]["total_s"]:
                break
            detail(f"{law:<4}{len(group):8}{row['total_s']:11.2f}{100 * row['margin_m']:14.3f}"
                  f"{row['kp']:8g}{row['ki']:8.3g}{row['kd']:8.3g}")
    return winners


def print_comparison(group, label):
    """Keep all ties visible without repeating the shared planner settings."""
    if not group:
        detail(f"{label:<10}     0")
        return
    for index, row in enumerate(group):
        if row["total_s"] != group[0]["total_s"]:
            break
        name = label if index == 0 else "  tie"
        count = str(len(group)) if index == 0 else ""
        detail(f"{name:<10}{count:>6}{row['total_s']:10.2f}{100 * row['margin_m']:13.3f}"
              f"{row['offset_m']:12g}{row['a_lat_max']:15g}"
              f"{row['k_delta']:4g}{row['k_vx']:4g}")


def print_note(title, text):
    """Wrap a short explanation independently of the source line breaks."""
    print(f"\n{title}")
    print(fill(" ".join(text.split()), width=74, initial_indent="  ", subsequent_indent="  "))


def print_best(valid, strategy=None):
    """Show the fastest valid settings, including ties, in time order."""
    heading = "Fastest valid run"
    if strategy:
        heading = f"{strategy} preview ({len(valid)} valid)"
    detail(f"\n{heading}")
    if not valid:
        return

    for index, row in enumerate(valid):
        if row["total_s"] != valid[0]["total_s"]:
            break
        if index:
            detail("\nTied configuration")
        detail(f"  Total time          {row['total_s']:.2f} s")
        detail(f"  Minimum clearance   {100 * row['margin_m']:.3f} cm")
        laps = "   ".join(f"C{i}  {row[key]:.2f} s" for i, key in enumerate(("lap1", "lap2", "lap3"), 1))
        detail(f"  Lap times           {laps}")

        preview = row.get("look_ahead", row.get("straight_m"))
        steering = f"{preview:g} m"
        if strategy == "Adaptive":
            steering = f"{preview:g} m straight, {row['bend_m']:g} m bend"
        ceiling = "Uncapped" if row["v_top"] == inf else f"{row['v_top']:g} m/s"

        detail("\nPlanner settings")
        detail(f"  Steering preview    {steering}")
        detail(f"  Speed ceiling       {ceiling:<12}  Speed preview     {row['speed_look']:g} m")
        detail(f"  Lateral budget      {row['a_lat_max']:g} m/s²".ljust(36)
              + f"Grid spacing      {row['ds']:g} m")
        detail(f"  Planned braking     {row['a_dec']:g} m/s²".ljust(36)
              + f"Steering gain     {row['k_delta']:g}")
        if strategy == "Adaptive":
            detail(f"  Curvature scale     {row['curvature_scale']:g} 1/m")
        if "k_vx" in row:
            detail(f"  Speed gain          {row['k_vx']:g} 1/s")
        if "offset_m" in row:
            detail(f"  Path amplitude      {row['offset_m']:g} m")


def print_summary(summary, start):
    """Compare the measured three-lap totals with the baseline."""
    baseline_time = summary["1. Baseline"]["total_s"]
    print("\nThree-circuit results")
    print("-" * 67)
    print(f"{'Experiment':<23} {'Time (s)':>9} {'Clearance (cm)':>14} {'Saved vs baseline':>18}")
    for label, row in summary.items():
        elapsed = row["total_s"]
        saving = (baseline_time - elapsed) / baseline_time
        print(f"{label:<23} {elapsed:9.2f} {100 * row['margin_m']:14.3f} {saving:18.2%}")
    best = min(summary.values(), key=lambda row: (row["total_s"], -row["margin_m"]))
    print("-" * 67)
    print(f"Best tested  {best['total_s']:.2f} s  |  {100 * best['margin_m']:.3f} cm clearance"
          f"  |  {baseline_time - best['total_s']:.2f} s saved")
    print(f"Completed in {perf_counter() - start:.2f} s.")
