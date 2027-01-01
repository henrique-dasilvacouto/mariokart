"""Compare braking, speed planning, steering and paths across three circuits."""

# Run all experiments sequentially
# Run with: > python doe.py --all

import argparse
import logging
import sys
from inspect import getdoc
from math import inf
from time import perf_counter

import doe_utils as utils

# Shared speed preview (m), spatial step (m) and steering gain.
FIXED = {"speed_look": 4.0, "ds": 0.5, "k_delta": 2.0}

UNCAPPED = dict(FIXED, a_dec=6, v_top=inf)


# ====================================================================
# Experiment 1 — Baseline and reference checks
# Run with: > python doe.py --experiment_1
# ====================================================================

def experiment_1_baseline():
    """
    Hypothesis
    Raising the constant speed target from 12 to 12.5 m/s may reduce
    total time while keeping all three laps within the track limits.
    """

    # Step 1 — Verify the reference laps and expected boundary violations.
    rows = utils.check_references()

    # Step 2 — Isolate the two runs with identical baseline steering.
    original = rows["Baseline"]
    faster = rows["12.5 m/s target"]

    # Step 3 — Compare the time saved with the boundary violation.
    utils.print_note(
        "Finding",
        f"12.5 m/s saved {original['total_s'] - faster['total_s']:.2f} s "
        f"but exceeded the C2 boundary by {-1000 * faster['margin_m']:.2f} mm.",
    )
    return {"1. Baseline": original, "1. Initial speed plan": rows["4 m preview, 20 m/s cap"]}


# ====================================================================
# Experiment 2 — Braking and clearance
# Run with: > python doe.py --experiment_2
# ====================================================================

def experiment_2_braking():
    """
    Hypothesis
    The fastest feasible braking plan may already leave the extra
    20 cm of clearance used in the initial design.
    """

    # Step 1 — Vary the lateral acceleration budget and braking magnitude (m/s²).
    lateral_budgets = [7.0, 7.5, 8.0, 8.5]
    braking_limits = [5.0, 6.0]

    # Step 2 — Keep steering preview at 4 m and the speed ceiling at 20 m/s.
    trials = utils.combinations(
        FIXED,
        look_ahead=[4.0],
        v_top=[20.0],
        a_lat_max=lateral_budgets,
        a_dec=braking_limits,
    )

    # Step 3 — Evaluate all eight combinations on the three circuits.
    winners, valid = utils.sweep(trials, "experiment_2.csv")

    # Step 4 — Measure the time cost of the additional clearance reserve.
    reserved = next(row for row in valid if row["margin_m"] >= 0.20)
    cost = reserved["total_s"] - winners["Best"]["total_s"]
    utils.print_note(
        "Finding",
        f"The 20 cm reserve cost {cost:.2f} s. The fastest qualifying run took "
        f"{reserved['total_s']:.2f} s.",
    )
    return {"2. Braking": winners["Best"]}


# ====================================================================
# Experiment 3 — Steering preview and speed ceiling
# Run with: > python doe.py --experiment_3
# ====================================================================

def experiment_3_preview_and_ceiling():
    """
    Hypothesis
    Removing the speed ceiling may improve lap times,
    depending on the steering preview distance.
    """

    # Step 1 — Vary the preview and ceiling held fixed in Experiment 2.
    steering_previews = [1.5, 3.0, 4.0, 5.0, 6.0, 8.0]  # m
    lateral_budgets = [7.0, 8.0, 8.5]  # m/s²
    speed_ceilings = [20.0, inf]  # m/s, with inf removing the ceiling

    # Step 2 — Cross the three factors at a braking magnitude of 6 m/s².
    trials = utils.combinations(
        FIXED,
        look_ahead=steering_previews,
        a_lat_max=lateral_budgets,
        v_top=speed_ceilings,
        a_dec=[6.0],
    )

    # Step 3 — Evaluate all 36 combinations on the three circuits.
    winners, valid = utils.sweep(trials, "experiment_3.csv")

    # Step 4 — Isolate the effect of the ceiling at two preview distances.
    times = {(r["look_ahead"], r["v_top"]): r["total_s"]
             for r in valid if r["a_lat_max"] == 8}
    utils.print_note(
        "Finding",
        "At 8 m/s², removing the ceiling changed time by "
        f"{times[5, inf] - times[5, 20]:+.2f} s at 5 m preview and "
        f"{times[1.5, inf] - times[1.5, 20]:+.2f} s at 1.5 m.",
    )
    return {"3. Preview and ceiling": winners["Best"]}


# ====================================================================
# Experiment 4 — Fixed versus variable steering preview
# Run with: > python doe.py --experiment_4
# ====================================================================

def experiment_4_variable_steering():
    """
    Hypothesis
    Adjusting steering preview to local curvature may beat a fixed
    preview at the same lateral acceleration budget.
    """

    # Step 1 — Define fixed and variable (straight, bend) preview pairs in metres.
    budgets = [7, 7.5, 8, 8.25, 8.5, 9]
    fixed_pairs = [(d, d) for d in (3, 3.5, 4, 4.5, 5, 5.5, 6)]
    variable_pairs = [(5, 3), (6, 3), (6, 4), (7, 3), (7, 4), (7, 5), (3, 6)]

    # Step 2 — Give both strategies seven trials at each lateral budget.
    plans = [(budget, straight, bend) for budget in budgets
             for straight, bend in fixed_pairs + variable_pairs]
    trials = utils.steering_trials(UNCAPPED, plans, curvature_scale=0.05)

    # Step 3 — Evaluate both strategies without a speed ceiling.
    winners, valid = utils.sweep(trials, "experiment_4.csv", utils.path_controller)

    # Step 4 — Compare the best of each strategy at the same 8 m/s² budget.
    matched = [r for r in valid if r["a_lat_max"] == 8]
    fixed = next(r for r in matched if r["straight_m"] == r["bend_m"])
    adaptive = next(r for r in matched if r["straight_m"] != r["bend_m"])
    utils.print_note(
        "Finding",
        "At 8 m/s², adaptive preview saved "
        f"{fixed['total_s'] - adaptive['total_s']:.2f} s. The best adaptive "
        f"run used {winners['Adaptive']['a_lat_max']} m/s².",
    )
    return {f"4. Steering / {name}": row for name, row in winners.items()}


# ====================================================================
# Experiment 5 — Alternative planning lines
# Run with: > python doe.py --experiment_5
# ====================================================================

def experiment_5_alternative_paths():
    """
    Hypothesis
    Moving the planning line away from the centreline may reduce
    lap times for both fixed and adaptive steering preview.
    """

    # Step 1 — Reuse four (lateral budget, straight preview, bend preview) plans.
    plans = [(8, 5, 5), (8, 7, 3), (8.25, 4, 4), (8.25, 6, 4)]

    # Step 2 — Include zero as the centreline control and reverse the shift below zero.
    offsets = [-0.5, -0.25, 0, 0.1, 0.25, 0.5, 1, 1.25, 1.5, 2, 2.5, 3]
    trials = utils.steering_trials(UNCAPPED, plans, curvature_scale=0.05, offsets=offsets)

    # Step 3 — Evaluate each candidate against the original track boundaries.
    winners, valid = utils.sweep(trials, "experiment_5.csv", utils.path_controller)

    # Step 4 — Match each winner to its centreline run at identical settings.
    for name, winner in winners.items():
        control = next(r for r in valid if r["offset_m"] == 0 and all(
            r[key] == winner[key] for key in ("straight_m", "bend_m", "a_lat_max")
        ))
        utils.print_note(
            "Finding",
            f"{name} preview at {winner['offset_m']} m amplitude "
            f"saved {control['total_s'] - winner['total_s']:.2f} s "
            f"against its own centreline run ({control['total_s']:.2f} s).",
        )
    return {f"5. Path / {name}": row for name, row in winners.items()}


# ====================================================================
# Experiment 6 — Planning and feedback refinement
# Run with: > python doe.py --experiment_6
# ====================================================================

def experiment_6_refinement():
    """
    Hypothesis
    Refining the speed plan around the 1 m path offset and tuning both
    feedback gains may improve on the best runs from Experiment 5.
    """

    # Step 1 — Keep both steering policies and include their original settings.
    previews = [(4, 4), (6, 4)]
    plans = []
    for straight, bend in previews:
        fixed = dict(ds=0.5, v_top=inf, straight_m=straight, bend_m=bend,
                     curvature_scale=0.05, k_delta=2.0, k_vx=2.0)
        plans.extend(utils.combinations(
            fixed,
            offset_m=[0.8, 1.0, 1.2],
            a_lat_max=[8.25, 8.5, 9.0],
            speed_look=[3.0, 4.0],
            a_dec=[5.0, 6.0],
        ))

    # Step 2 — Rank plans before changing either feedback gain.
    utils.detail("Kδ = steering gain, Kv = speed gain (1/s). Lap details are in the CSVs.")
    utils.detail("\nPart A — Path amplitude, lateral budget, speed preview and braking")
    best_plans, valid = utils.sweep(
        plans, "experiment_6a.csv", utils.path_controller, compact=True,
    )

    # Step 3 — Cross both gains beyond the initial 2.5 boundary, retaining (2, 2).
    levels = [1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0]
    gains = []
    for winner in best_plans.values():
        settings = {key: winner[key] for key in plans[0]}
        gains.extend(utils.combinations(
            settings, k_delta=levels, k_vx=levels,
        ))

    utils.detail("\nPart B — Steering and speed gains")
    winners, _ = utils.sweep(
        gains, "experiment_6b.csv", utils.path_controller, compact=True,
    )

    # Step 4 — Separate the effect of planning from the effect of feedback.
    for name, winner in winners.items():
        plan = best_plans[name]
        control = next(row for row in valid if row["straight_m"] == plan["straight_m"]
                       and row["offset_m"] == 1 and row["a_lat_max"] == 8.25
                       and row["speed_look"] == 4 and row["a_dec"] == 6)
        utils.print_note(
            f"Finding — {name} preview",
            f"Planning saved {control['total_s'] - plan['total_s']:.2f} s "
            f"from {control['total_s']:.2f} s. Tuning the gains on that plan "
            f"saved another {plan['total_s'] - winner['total_s']:.2f} s.",
        )
    return {f"6. Tuning / {name}": row for name, row in winners.items()}


# ====================================================================
# Experiment 7 — Path amplitude and the lateral budget
# Run with: > python doe.py --experiment_7
# ====================================================================

def experiment_7_path_and_budget():
    """
    Hypothesis
    A larger offset may keep the kart on track above the 9 m/s² budget
    where the fixed preview search ended in Experiment 6.
    """

    # Step 1 — Cross the original and tuned gains with the same six plans.
    trials = []
    budgets = [9.0, 9.5, 10.0]
    for steering_gain, speed_gain in [(2, 2), (5, 4)]:
        fixed = dict(UNCAPPED, straight_m=4, bend_m=4, curvature_scale=0.05,
                     k_delta=steering_gain, k_vx=speed_gain)
        trials.extend(utils.combinations(
            fixed, offset_m=[1.0, 1.2], a_lat_max=budgets,
        ))

    # Step 2 — Keep invalid runs so we can see where each path fails.
    winners, valid = utils.sweep(trials, "experiment_7.csv", utils.path_controller)

    # Step 3 — Compare each budget at the tuned gains and fixed 4 m preview.
    utils.detail("\nTuned gains (5, 4)      1.0 m offset    1.2 m offset")
    for budget in budgets:
        times = {r["offset_m"]: f"{r['total_s']:.2f} s" for r in valid
                 if r["k_delta"] == 5 and r["a_lat_max"] == budget}
        utils.detail(f"  {budget:4.1f} m/s²          {times.get(1.0, 'invalid'):>15}"
              f"{times.get(1.2, 'invalid'):>16}")

    control = next(r for r in valid if r["k_delta"] == 5 and r["offset_m"] == 1
                   and r["a_lat_max"] == 9)
    best = winners["Fixed"]
    utils.print_note(
        "Finding",
        f"The {best['offset_m']:g} m offset at {best['a_lat_max']:g} m/s² "
        f"saved {control['total_s'] - best['total_s']:.2f} s over Experiment 6.",
    )
    return {"7. Path and budget": best}


# ====================================================================
# Experiment 8 — Is curvature-based speed limiting necessary?
# Run with: > python doe.py --experiment_8
# ====================================================================

def experiment_8_corner_limits():
    """
    Hypothesis
    The acceleration and braking passes alone may keep the kart on track
    without a curvature-based speed limit.
    """

    # Step 1 — Remove only the lateral budget from the Experiment 7 winner.
    fixed = dict(UNCAPPED, straight_m=4, bend_m=4, curvature_scale=0.05, k_delta=5)
    trials = [dict(fixed, offset_m=1.2, a_lat_max=inf, k_vx=4)]

    # Step 2 — Halve the offset and budget steps around the last valid run.
    trials.extend(utils.combinations(
        fixed, offset_m=[1.1, 1.2, 1.3], a_lat_max=[9.25, 9.5, 9.75], k_vx=[4, 5],
    ))

    utils.detail("Fixed 4 m preview. Kδ = steering gain, Kv = speed gain (1/s).")
    winners, valid = utils.sweep(
        trials, "experiment_8.csv", utils.path_controller, compact=True,
    )

    # Step 3 — Compare the unrestricted run with its matched reference.
    control = next(r for r in valid if r["offset_m"] == 1.2
                   and r["a_lat_max"] == 9.5 and r["k_vx"] == 4)
    unrestricted = any(r["a_lat_max"] == inf for r in valid)
    fastest = winners["Fixed"]["total_s"]
    ties = [row for row in valid if row["total_s"] == fastest]
    best = max(ties, key=lambda row: row["margin_m"])
    utils.print_note(
        "Finding",
        f"Without the lateral budget the kart {'passed' if unrestricted else 'failed'} "
        f"the three-circuit test. {len(ties)} settings matched the best time of "
        f"{fastest:.2f} s. The largest clearance was {100 * best['margin_m']:.2f} cm "
        f"versus {100 * control['margin_m']:.2f} cm in Experiment 7.",
    )
    return {"8. Corner limits": best}


# ====================================================================
# Experiment 9 — Speed feedback with P, PI and PID
# Run with: > python doe.py --experiment_9
# ====================================================================

def experiment_9_speed_feedback():
    """
    Hypothesis
    Integral action may reduce persistent speed error, while derivative
    action may improve braking transitions enough to save time.
    """

    # Hold the Experiment 8 path and steering fixed to isolate the speed loop.
    plan = dict(UNCAPPED, straight_m=4, bend_m=4, curvature_scale=0.05,
                k_delta=5, offset_m=1.3, a_lat_max=9.5)

    # Step 1 — Extend the proportional range on both sides of Experiment 6.
    gains = [1, 2, 4, 6, 8, 12]
    trials = [dict(law="P", kp=kp, ki=0, kd=0, filter_s=0) for kp in gains]

    # Step 2 — Accumulate one proportional contribution in 1 or 3 seconds
    # at constant error, while the actuator is free to respond.
    for kp in gains:
        for integral_time in (1, 3):
            trials.append(dict(law="PI", kp=kp, ki=kp / integral_time, kd=0, filter_s=0))

    # Step 3 — Add one or three samples of derivative time to each PI design.
    pi_trials = [trial for trial in trials if trial["law"] == "PI"]
    for pi in pi_trials:
        for derivative_time in (0.02, 0.06):
            trials.append(dict(pi, law="PID", kd=pi["kp"] * derivative_time,
                               filter_s=0.08))

    valid = utils.feedback_sweep(plan, trials)
    winners = utils.print_feedback_results(valid)
    if len(winners) == 3:
        p, pi, pid = (winners[law] for law in ("P", "PI", "PID"))
        utils.print_note(
            "Finding",
            f"Relative to the best P run, the best PI and PID times changed by "
            f"{pi['total_s'] - p['total_s']:+.2f} s and "
            f"{pid['total_s'] - p['total_s']:+.2f} s. The P controller reached "
            f"an acceleration limit on {p['saturated_pct']:.1f}% of updates.",
        )
    return {f"9. Speed / {law}": row for law, row in winners.items()}


# ====================================================================
# Experiment 10 — Steering and speed preview after tuning
# Run with: > python doe.py --experiment_10
# ====================================================================

def experiment_10_previews():
    """
    Hypothesis
    With the tuned gains and offset path, steering and braking may
    benefit from looking different distances ahead.
    """

    # Step 1 — Preserve the Experiment 9 control and its proportional gains.
    plan = dict(UNCAPPED, offset_m=1.3, curvature_scale=0.05, k_delta=5, k_vx=4)
    steering_previews = [1.5, 2, 2.5, 3, 3.5, 4]
    speed_previews = [4, 6, 8, 9, 10, 11, 12]
    budgets = [9, 9.5, 10]

    # Step 2 — Cross both previews at three neighbouring lateral budgets.
    trials = []
    for distance in steering_previews:
        fixed = dict(plan, straight_m=distance, bend_m=distance)
        trials.extend(utils.combinations(fixed, speed_look=speed_previews, a_lat_max=budgets))
    # Step 3 — Probe five gaps around the coarse winner (2.5 m, 8 m).
    # These are exploratory checks, selected after inspecting the first grid.
    for steering, speed in [(2.5, 7), (2.5, 7.5), (2.5, 8.5), (2.25, 8), (2.75, 8)]:
        trials.append(dict(plan, straight_m=steering, bend_m=steering,
                           speed_look=speed, a_lat_max=9.5))
    valid = utils.preview_sweep(trials)

    # Step 4 — Compare the fastest feasible times and break ties by clearance.
    control = next(r for r in valid if r["straight_m"] == r["speed_look"] == 4
                   and r["a_lat_max"] == 9.5)
    ties = [r for r in valid if r["total_s"] == valid[0]["total_s"]]
    best = max(ties, key=lambda r: r["margin_m"])
    utils.print_best(valid, "Fixed")
    utils.print_note(
        "Finding",
        f"Looking {best['straight_m']:g} m ahead for steering and "
        f"{best['speed_look']:g} m for speed saved {control['total_s'] - best['total_s']:.2f} s. "
        f"Steering reached its limit on {best['steer_limit_pct']:.1f}% of updates "
        f"versus {control['steer_limit_pct']:.1f}% for the reference.",
    )
    return {"10. Preview tuning": best}


# ====================================================================
# Experiment 11 — Spatial grid sensitivity
# Run with: > python doe.py --experiment_11
# ====================================================================

def experiment_11_grid():
    """
    Hypothesis
    Redistributing the same number of points towards slow bends may
    reduce lap time compared with equal spacing around the full lap.
    """
    # Step 1 — Reproduce the uncapped centreline control from Experiment 3.
    settings = dict(UNCAPPED, look_ahead=5, a_lat_max=8, k_vx=2, offset_m=0)

    # Step 2 — Match the point count and closing segment treatment.
    rows = utils.grid_sweep(settings, ["fixed", "uniform", "adaptive"])
    uniform, adaptive = rows["uniform"], rows["adaptive"]

    # Step 3 — Compare the two matched grids separately from the fixed control.
    change = adaptive["total_s"] - uniform["total_s"]
    utils.print_note("Finding", f"Redistribution changed total time by {change:+.2f} s. "
                     f"Clearance changed from {100 * uniform['margin_m']:.2f} cm "
                     f"to {100 * adaptive['margin_m']:.2f} cm.")
    return {f"11. Grid / {mode}": row for mode, row in rows.items()}


EXPERIMENTS = {
    1: ("Baseline and reference checks", experiment_1_baseline),
    2: ("Braking and clearance", experiment_2_braking),
    3: ("Steering preview and speed ceiling", experiment_3_preview_and_ceiling),
    4: ("Fixed versus variable steering preview", experiment_4_variable_steering),
    5: ("Alternative planning lines", experiment_5_alternative_paths),
    6: ("Planning and feedback refinement", experiment_6_refinement),
    7: ("Path amplitude and the lateral budget", experiment_7_path_and_budget),
    8: ("Is curvature-based speed limiting necessary?", experiment_8_corner_limits),
    9: ("Speed feedback with P, PI and PID", experiment_9_speed_feedback),
    10: ("Steering and speed preview after tuning", experiment_10_previews),
    11: ("Spatial grid sensitivity", experiment_11_grid),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    for number, (title, _) in EXPERIMENTS.items():
        mode.add_argument(f"--experiment_{number}", action="store_const",
                          dest="experiment", const=number, help=title)
    mode.add_argument("--all", action="store_true", help="Run all experiments in order")
    args = parser.parse_args()

    if args.all:
        print("Full replay. Use --experiment_N for settings, ties and lap details.")
    else:
        logging.basicConfig(level=logging.INFO, format="%(message)s", stream=sys.stdout)
    start = perf_counter()
    summary = {}
    selected = EXPERIMENTS if args.all else [args.experiment]
    for number in selected:
        title, run = EXPERIMENTS[number]
        heading = f"Experiment {number} — {title}"
        print(f"\n{heading}", flush=True)
        if not args.all:
            print("=" * len(heading))
            utils.print_note("Hypothesis", getdoc(run).removeprefix("Hypothesis"))
            print()
        summary.update(run())

    if args.all:
        utils.print_summary(summary, start)


if __name__ == "__main__":
    main()
