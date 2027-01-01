# Mario Kart — assignment runbook

## Selected controller — Experiment 10

Run `python -B mariokart-henrique/time_optimal_controller.py` from the root.
The standalone result is 86.26 s (26.68, 29.74, 29.84 s).
See the [selection and verification record](refactor-01-revisiting-the-doe.md#standalone-controller-verification).
The following sections document the original 92.64 s design.

## Progress — 31 December 2026

[Block C experiment](#5-block-c-doe-stage-1-lateral-budget-and-braking-15-min) · [Block D experiment](#6-block-d-doe-stage-2-steering-look-ahead-15-min) · [Technical report](../REPORT.md)

Blocks A–E are complete. [Final validation](#final-validation) includes measured commands and sector times. Earlier trial results below are reference values until reproduced.

- [x] Setup — verified the `4sc000-mariokart` environment and documentation commit `9830c03`.
- [x] A — reproduced all three baseline times.
- [x] B — implemented the planner inside `time_optimal_controller` and verified all three laps from the repository with the CLI commands below.

| Circuit | Baseline (s) | Planner (s) | Time saved (s) | Planner excursion (m) |
|---|---:|---:|---:|---:|
| 1 | 29.44 | 28.86 | 0.58 | 3.28 |
| 2 | 33.82 | 31.76 | 2.06 | 3.41 |
| 3 | 33.32 | 32.02 | 1.30 | 3.76 |
| **Total / worst** | **96.58** | **92.64** | **3.94** | **3.76** |

All six laps finished on track. The planner saved **4.08%** overall. Circuit 3 had the smallest margin at **0.24 m**, just 0.04 m above the selection threshold.

- [x] B — committed as `04f1ae6`.
- [x] C — ran all eight settings across three circuits. Six met the 0.20 m margin. Retain the controller defaults of 8.0 m/s² lateral acceleration and 6.0 m/s² braking.
- [x] C — documented in `5cb7a41`.
- [x] D — tested eight steering configurations. Keep 4 m steering preview at 8 m/s² lateral budget.
- [x] D — documented in `0f83817`.
- [x] E — froze controller `04f1ae6` unchanged. All three laps passed. Total 92.64 s.
- [x] E — committed in `a6573f4`. Replacing only the supplied controller in memory reproduced 28.86, 31.76 and 32.02 s, all valid. The rest of `mariokart.py` and all of `tracks.py` matched the supplied Python backup.
- [x] All runnable files live in [mariokart-henrique/](../mariokart-henrique/README.md). Edit the controller only in [time_optimal_controller.py](../mariokart-henrique/time_optimal_controller.py). Run the commands below from the repository root.
- [x] F — report committed in `c138195`. [Markdown](../REPORT.md) · [PDF](../mariokart-henrique/REPORT.pdf)
- [x] G — [Timed narration and rehearsal questions](video-script.md). Suggested commit — `docs: prepare video narration and rehearsal checks`
- [x] F — rebuilt the [PDF](../mariokart-henrique/REPORT.pdf) with the author and automatic local build date. After saving edits in Obsidian, run `sh build-report.sh` from the repository root.
- [x] H — the controller refactor preserved all 4,635 command pairs from `c138195`. The submitted function now lives in its own file. The simulator is the unmodified course version.
- [ ] G/H — prepare visuals, rehearse, record and verify the exported video. Zip the Mario Kart submission folder manually.

**Submission check** — [Assignment brief](../reference/Project1_MarioKart_Challenge.pdf), pp. 4–5, specifies the function and a video of at most four minutes on Canvas. The brief does not list a separate report. Video and discussion count for 30%, methodology 30%, performance 25% and code quality and reproducibility 15%. Performance is relative to other submissions.

Course references — [index](course-index.md) and [methodology](course-methodology-context.md).

The deadline is on Canvas (31 Jan 2027 per your course note). This plan targets a single sitting-block, not the deadline.

## 0. What I already tested (so you don't have to)

I ran the planner below on all three circuits in the course conda environment. Results are deterministic, so you should get the same numbers.

| Controller | Circuit 1 | Circuit 2 | Circuit 3 | Total | Worst excursion |
|---|---|---|---|---|---|
| Baseline (given) | 29.44 s | 33.82 s | 33.32 s | 96.58 s | 3.65 m |
| Stub (given) | 35.04 s | 36.06 s | 35.22 s | 106.32 s | 2.62 m |
| **Planner, recommended settings** | **28.86 s** | **31.76 s** | **32.02 s** | **92.64 s** | **3.76 m** |

The planner beats the baseline by 4.08%. At a lateral budget of 8.5 m/s², braking at 5.0 m/s² left only 0.03 m of clearance. With 6.0 m/s² braking, only circuit 3 exceeded the boundary (4.011 m excursion).

Be honest in the report: 92.64 s is a modest gain. Racing-line optimisation (Step 6) is the only option I have not tested that could go further.

## 1. Time budget

| Block | Time | Output |
|---|---|---|
| A. Setup and baseline check | 10 min | Baseline reproduced |
| B. Insert the planner | 15 min | Final controller in `time_optimal_controller.py`, reproduces 92.64 s |
| C. DOE stage 1: lateral budget and braking | 15 min | Table filled, winner chosen |
| D. DOE stage 2: steering look-ahead | 15 min | Table filled, winner chosen |
| E. Freeze and validate | 15 min | Clean run, figures made |
| F. Report: fill `REPORT.md` | 30 min | Report complete |
| G. Video: record and export | 40 min | Video under 4 minutes |
| H. Final checks and commit | 15 min | Repo ready |
| **Total** | **~2 h 45 min** | |

Do the blocks in order. Do not start C until B reproduces 92.64 s.

## 2. Setup (run once per session)

```bash
conda activate 4sc000-mariokart
cd ~/workspace/TUe-Master_AI_and_ES/Masters-database/4SC000_2026-GS2/Assignment_01-MarioKart
```

If `conda activate` is not recognised, use the full path `~/Applications/miniconda3/envs/4sc000-mariokart/bin/python` in place of `python`.

## 3. Block A: check the baseline (10 min)

```bash
python mariokart-henrique/mariokart.py --track 1 --controller baseline --no-animate
python mariokart-henrique/mariokart.py --track 2 --controller baseline --no-animate
python mariokart-henrique/mariokart.py --track 3 --controller baseline --no-animate
```

Expected: 29.44 s, 33.82 s, 33.32 s. If these do not match, stop and check your environment before going further.

The supplied test writes `trajectories.png` in its working directory.

## 4. Block B: insert the planner (15 min)

The controller samples centreline curvature every 0.5 m and converts it to a corner speed limit. A forward pass limits acceleration. A backward pass lowers the approach speed where braking is needed. The controller caches the resulting profile and looks 4 m ahead for both steering and speed.

Keep the [template](templates/planner_block.py) for reference only. Its module-level definitions fall outside the permitted function. The implementation uses local calculations and function defaults instead.

Then check:

```bash
python mariokart-henrique/time_optimal_controller.py
```

**Checkpoint:** 92.64 s total, all three laps valid. See the progress log above.

## 5. Block C: DOE stage 1, lateral budget and braking (15 min)

**Why:** the two most sensitive parameters are the lateral acceleration budget (`a_lat_max`), which sets corner speed, and the braking deceleration (`a_dec`), which sets how early the kart brakes.

**Run:** `python mariokart-henrique/doe.py --experiment_2`. The grid is already set to 4 × 2 = 8 runs. It takes about 10 seconds. It writes `mariokart-henrique/output-experiments/experiment_2.csv`.

**Decision rule** (use it every time, so the choice is not arbitrary):
1. Discard infeasible rows (laps not finished, or worst excursion over 4 m).
2. Discard rows whose margin is under 0.2 m. This is a safety margin against the boundary.
3. Of what remains, pick the lowest total.

**Verified on `04f1ae6`** using the grid in `doe.py` in memory without CSV export. Steering and speed preview were both 4 m. The speed ceiling was 20 m/s.

**Question.** Does allowing higher corner speeds reduce total time without using up the 0.20 m reserve? For each lateral budget, compare the two braking settings while keeping both preview distances and the speed ceiling fixed.

**Measurements.** Each row uses one controller configuration across all three circuits. Times are in seconds, acceleration magnitudes in m/s². Margin is 4 m minus the largest excursion across the three laps. A negative margin invalidates the run. The additional 0.20 m reserve is our design choice.

| Lateral | Braking | C1 | C2 | C3 | Total | Margin (m) | Decision |
|---:|---:|---:|---:|---:|---:|---:|---|
| 7.0 | 5.0 | 29.76 | 32.04 | 32.24 | 94.04 | 0.82 | Slower |
| 7.0 | 6.0 | 29.54 | 31.96 | 32.18 | 93.68 | 0.77 | Slower |
| 7.5 | 5.0 | 29.36 | 31.88 | 32.10 | 93.34 | 0.55 | Slower |
| 7.5 | 6.0 | 29.18 | 31.82 | 32.06 | 93.06 | 0.50 | Slower |
| 8.0 | 5.0 | 29.02 | 31.80 | 32.06 | 92.88 | 0.29 | Slower |
| **8.0** | **6.0** | **28.86** | **31.76** | **32.02** | **92.64** | **0.24** | **Selected** |
| 8.5 | 5.0 | 28.72 | 31.78 | 32.06 | 92.56 | 0.03 | Below reserve |
| 8.5 | 6.0 | 28.60 | 31.76 | 32.02 | 92.38 | −0.01 | Off track on C3 |

**Interpretation.** At a lateral budget of 8.0, increasing planned braking from 5 to 6 saved 0.24 s. Circuit 1 accounted for 0.16 s of that gain. The margin fell by 0.05 m but still passed. Raising the lateral budget again to 8.5 at the same braking setting saved another 0.26 s entirely on circuit 1. Circuit 3 gained no time and reached 4.011 m excursion. The same change that benefits one circuit can invalidate the shared controller on another.

**Decision.** Keep `a_lat_max=8.0` and `a_dec=6.0`. The quickest on-track alternative (8.5, 5.0) saved 0.08 s at the cost of 0.21 m clearance. Six of eight settings passed both checks. Block D will test whether changing steering preview improves that trade-off.

## 6. Block D: DOE stage 2, steering look-ahead (15 min)

**Question.** How far ahead should the steering controller aim? A more distant target can steer the kart across a bend earlier. We tested whether time savings justified the resulting loss of clearance at the selected lateral budget and a more conservative one.

**Method.** We ran 24 laps on controller revision `04f1ae6`. Only lateral budget and steering preview varied. Braking stayed at 6 m/s², the speed ceiling at 20 m/s and speed preview at 4 m. The 4 m steering cases reproduced Block C at both budgets. We applied the 0.20 m reserve to unrounded measurements.

**Measurements.** C1–C3 are lap times in seconds. E1–E3 are peak excursions in metres. Margin is 4 m minus the largest excursion. The off-track total is shown for diagnosis only.

| Budget (m/s²) | Preview (m) | C1 | C2 | C3 | Total (s) | E1 | E2 | E3 | Margin (m) | Decision |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 7 | 3 | 29.48 | 32.10 | 32.18 | 93.76 | 2.71 | 2.78 | 2.78 | 1.22 | Slower |
| 7 | 4 | 29.54 | 31.96 | 32.18 | 93.68 | 3.06 | 2.96 | 3.23 | 0.77 | Slower |
| 7 | 5 | 29.60 | 31.80 | 32.10 | 93.50 | 3.22 | 3.32 | 3.41 | 0.59 | Slower |
| 7 | 6 | 29.54 | 31.62 | 31.96 | 93.12 | 3.23 | 3.66 | 3.53 | 0.34 | Slower |
| 8 | 3 | 28.84 | 32.08 | 32.00 | 92.92 | 2.92 | 3.20 | 3.20 | 0.80 | Slower |
| 8 | 4 | 28.86 | 31.76 | 32.02 | 92.64 | 3.28 | 3.41 | 3.76 | 0.24 | Selected |
| 8 | 5 | 28.92 | 31.52 | 31.86 | 92.30 | 3.47 | 3.76 | 3.95 | 0.05 | Below reserve |
| 8 | 6 | 28.84 | 31.32 | 31.68 | 91.84 | 3.50 | 4.16 | 4.07 | -0.16 | Off track |

**Interpretation.** At 8 m/s², moving from 3 to 4 m saved 0.32 s on circuit 2 while costing 0.02 s each on circuits 1 and 3. The net gain was 0.28 s. The limiting circuit shifted from 2 to 3. Extending preview to 5 m saved another 0.34 s but left just 0.046 m on circuit 3. At 6 m, circuits 2 and 3 exceeded the boundary by 0.162 m and 0.074 m respectively.

At 7 m/s² all four previews met the reserve. Even the quickest of these (6 m) took 93.12 s, 0.48 s longer than the selected configuration. The acceptable preview range therefore depends on the lateral budget.

**Decision.** Six configurations passed both checks. Keep 4 m at 8 m/s² for the lowest qualifying total. If clearance takes priority, 3 m at the same budget gives 0.80 m clearance for a 0.28 s penalty.

**Reproduce.** Run this Python snippet with `PYTHONPATH=mariokart-henrique python` from the repo root. It prints the two settings, three lap times, total, three excursions, margin and validity without changing the Block C grid.

```python
import mariokart as mk
from time_optimal_controller import time_optimal_controller
from functools import partial
from itertools import product

for budget, preview in product((7, 8), (3, 4, 5, 6)):
    ctl = partial(time_optimal_controller, a_lat_max=budget, look_ahead=preview,
                  a_dec=6.0, speed_look=4.0, v_top=20.0)
    laps = [mk.simulate(i, ctl, animate=False) for i in (1, 2, 3)]
    times = [r["lap_time"] for r in laps]
    excursions = [r["max_excursion"] for r in laps]
    valid = all(r["finished"] and r["on_track"] for r in laps)
    print(budget, preview, *times, sum(times), *excursions, 4-max(excursions), valid)
```

## 7. Block E: freeze and validate (15 min)

### Final validation

**What was frozen?** The simulator and tracks at `0f83817` match `04f1ae6`. Both sweeps supported the existing defaults. The lateral budget is 8 m/s², braking magnitude 6 m/s², speed ceiling 20 m/s, grid spacing 0.5 m and both previews 4 m.

**Independent check.** All three default CLI runs reproduced the selected times. A second run recorded every command before integration and checked completion, track bounds, steering within ±25° and acceleration within [−6, 4] m/s². All 4,635 planner commands passed. The tightest clearance was 0.2446 m on circuit 3.

| Circuit | Time (s) | Excursion (m) | Commands | Steering range (°) | Acceleration range (m/s²) | Peak longitudinal speed (m/s) |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 28.86 | 3.2822 | 1,444 | −22.12 to 7.80 | −6.00 to 4.00 | 18.42 |
| 2 | 31.76 | 3.4116 | 1,589 | −10.54 to 18.70 | −6.00 to 4.00 | 19.89 |
| 3 | 32.02 | 3.7554 | 1,602 | −15.57 to 14.77 | −5.15 to 4.00 | 16.72 |

**Where did the time change?** We compared elapsed times over equal quarters of centreline distance. Each split uses the first sample reaching the threshold and the simulator's reported finish time. Positive values mean the planner was faster. Split resolution is 0.02 s.

| Circuit | 0–25% (s) | 25–50% (s) | 50–75% (s) | 75–100% (s) | Net saved (s) |
|---|---:|---:|---:|---:|---:|
| 1 | −0.32 | +0.82 | +0.08 | 0.00 | +0.58 |
| 2 | +1.78 | −0.18 | +0.32 | +0.14 | +2.06 |
| 3 | +0.42 | +0.14 | +0.36 | +0.38 | +1.30 |

**Reproduce** in the course environment. The first command runs all three laps. The second regenerates the figure.

```bash
python mariokart-henrique/time_optimal_controller.py
PYTHONPATH=mariokart-henrique python -m experiments.plot_results
```

The following diagnostic runs with `PYTHONPATH=mariokart-henrique python` from the repository root.

```python
import numpy as np
import mariokart as mk
from time_optimal_controller import time_optimal_controller

for i in (1, 2, 3):
    splits = []
    for ctl in (mk.baseline_controller, time_optimal_controller):
        log = []
        def record(state, s, grid, points, **kw):
            delta, ax = ctl(state, s, grid, points, **kw)
            log.append((s/grid[-1], state[3], np.degrees(delta), ax))
            return delta, ax
        r = mk.simulate(i, record, animate=False)
        s, v, d, a = np.array(log).T
        assert r["finished"] and r["on_track"]
        assert np.all(abs(d) <= 25) and np.all((-6 <= a) & (a <= 4))
        times = [0] + [np.flatnonzero(s >= q)[0]*mk.DT for q in (.25,.5,.75)] + [r["lap_time"]]
        splits.append(np.diff(times))
        print(i, ctl.__name__, len(log), r["lap_time"], r["max_excursion"],
              d.min(), d.max(), a.min(), a.max(), v.max())
    print("Quarter gains (s)", splits[0]-splits[1])
```

## 8. Block F: report (30 min)

The [technical report](../REPORT.md) supersedes the draft. The [nine-page PDF](../mariokart-henrique/REPORT.pdf) includes the baseline steering diagram on page 1, the excursion comparison on page 2, Unit 9 on page 3, braking on page 4 and the controlled comparison on page 7. Appendix A records both sweeps. Appendix B compares the four steering and speed combinations by circuit and lists the course sources. Run instructions live in the submission README.

### Why not raise the constant target?

For the opening question on page 1, I reran the supplied baseline with its original 6 m preview. Pass each target as `vx_ref` to `simulate` with `baseline_controller`. Times below include the finish times of invalid laps for comparison only.

| Target (m/s) | C1 (s) | C2 (s) | C3 (s) | Total (s) | Peak excursion (m) | Valid laps |
|---:|---:|---:|---:|---:|---:|---:|
| 12 | 29.44 | 33.82 | 33.32 | 96.58 | 3.6494 | 3 |
| 12.5 | 29.08 | 33.38 | 32.94 | 95.40 | 4.0023 | 2 |
| 13 | 28.82 | 33.10 | 32.70 | 94.62 | 4.3709 | 0 |
| 14 | 28.64 | 32.84 | 32.44 | 93.92 | 5.0018 | 0 |

At 12.5 m/s the CLI rounds circuit 2 to 4.00 m. The unrounded excursion invalidates the lap. This result depends on steering preview. At 4 m the same target passed with 0.0699 m clearance in 96.98 s, slower than the original baseline. The course starter controller also reproduced 106.32 s.

### Separating steering and speed

**Question.** How much of the gain comes from speed planning when steering is held fixed? The original baseline and selected controller differ in both settings.

**Method.** At revision `4dd9d05` we crossed two speed laws with two steering previews. All other defaults remained unchanged. We ran 12 laps and repeated the comparison directly from Appendix B.

| Target | Preview (m) | C1 (s) | C2 (s) | C3 (s) | Total (s) | Clearance (m) |
|---|---:|---:|---:|---:|---:|---:|
| Constant | 6 | 29.44 | 33.82 | 33.32 | 96.58 | 0.35 |
| Constant | 4 | 29.84 | 34.20 | 33.72 | 97.76 | 0.39 |
| Planned | 4 | 28.86 | 31.76 | 32.02 | 92.64 | 0.24 |
| Planned | 6 | 28.84 | 31.32 | 31.68 | 91.84 | −0.16 |

**Interpretation.** Shortening preview at constant speed cost 1.18 s. Replacing the target at 4 m saved 5.12 s. The net gain was 3.94 s. With planned speed at 6 m, circuits 2 and 3 left the track, so the apparent 91.84 s total cannot count.

**Decision for the video.** Explain why the two settings work together. Use the 13 m braking example to distinguish the planner's horizon from the feedback loop's 4 m lookup. The course notebook uses dynamic programming. Our implementation propagates speed bounds along the centreline.

## 9. Block G: video (40 min)

Start in Finder with the submission folder, then use the PDF questions as prompts. Pages 1–2 show baseline steering and excursion. Page 3 introduces Unit 9. Page 4 explains braking. Pages 5–7 cover tuning, gains and limitations. The [earlier script](video-script.md) is optional rehearsal material. Aim for 3:40.

Keep the recording local at `mariokart-henrique/presentation.mp4`. Check the final export is at most 4:00 and that narration and plot labels remain clear after compression.

## 10. Block H: final checks (15 min)

- [x] Verified the Mario Kart simulator and controller from a clean extraction. The current report PDF is in `mariokart-henrique/`.
- [ ] Add the final video and manually compress the Mario Kart submission folder.
- [ ] Remove any test attachments from Canvas. Check the actual ZIP and group membership before submitting by 31 January 2027 at 23:59. Confirm the submission receipt.

- `git status`: you should see only the intended changes. `trajectories.png` should be unchanged, unless you deliberately regenerate it.
- Run the controller command from Block E once more. Same numbers.
- Check the submission contains the function and video. Confirm the uploaded function matches the validated version.
- Check that `REPORT.md` contains the final table.

## 11. Rules that keep you on time

- Do not try racing-line optimisation (Step 6 of the old plan) unless blocks A–H are done with more than 30 minutes spare. It is the only way to beat 92.64 s, and it is not needed for a complete submission.
- The planner is deterministic. You do not need repeat runs. A single run per setting is enough.
- Keep the supplied simulator unchanged. Edit only `mariokart-henrique/time_optimal_controller.py` for controller changes.
- If a DOE result does not match this note, stop and compare your code with `notes/templates/planner_block.py` before continuing.

## 12. Files this plan uses

| File | Role |
|---|---|
| `notes/templates/planner_block.py` | Historical planner template only |
| `mariokart-henrique/doe.py` | Design-of-experiments sweep (Blocks C, D) |
| `experiments/plot_results.py` | Figure for the report and video (Block E) |
| `REPORT.md` | Report (Block F) |
| `notes/course-index.md` | Course material index |
| `notes/course-methodology-context.md` | Method justification |
