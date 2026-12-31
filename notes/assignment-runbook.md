# Mario Kart — assignment runbook

## Progress — 31 December 2026

[Block C experiment](#5-block-c-doe-stage-1-lateral-budget-and-braking-15-min) · [Block D experiment](#6-block-d-doe-stage-2-steering-look-ahead-15-min) · [Working report draft](#working-report-draft)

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
- [x] Repository layout — moved experiments, figures, reference files and this runbook. The simulator and supplied test remain in the root. Run commands from the repository root unless specified. Rechecked all three laps (92.64 s), ran all eight Block C settings and checked both plotting modules with file writes intercepted. See [README](../README.md).
- [ ] F — consolidate the verified draft into `REPORT.md` as supporting documentation.
- [ ] G/H — prepare the standalone function and record the video. Check runtime, playback and Canvas instructions before submission.

**Submission check** — [Assignment brief](../reference/Project1_MarioKart_Challenge.pdf), pp. 4–5, specifies the function and a video of at most four minutes on Canvas. The brief does not list a separate report. Video and discussion count for 30%, methodology 30%, performance 25% and code quality and reproducibility 15%. Performance is relative to other submissions.

Course references — [index](course-index.md) and [methodology](course-methodology-context.md).

The deadline is on Canvas (31 Jan 2027 per your course note). This plan targets a single sitting-block, not the deadline.

## 0. What I already tested (so you don't have to)

I ran the planner below on all three circuits in the course conda environment. Results are deterministic, so you should get the same numbers.

| Controller | Circuit 1 | Circuit 2 | Circuit 3 | Total | Worst excursion |
|---|---|---|---|---|---|
| Baseline (given) | 29.44 s | 33.82 s | 33.32 s | 96.58 s | 3.65 m |
| Stub (given) | 35.04 s | 36.06 s | 35.22 s | 106.32 s | 3.65 m |
| **Planner, recommended settings** | **28.86 s** | **31.76 s** | **32.02 s** | **92.64 s** | **3.76 m** |

The planner beats the baseline by 4.08%. At a lateral budget of 8.5 m/s², braking at 5.0 m/s² left only 0.03 m of clearance. With 6.0 m/s² braking, only circuit 3 exceeded the boundary (4.011 m excursion).

Be honest in the report: 92.64 s is a modest gain. Racing-line optimisation (Step 6) is the only option I have not tested that could go further.

## 1. Time budget

| Block | Time | Output |
|---|---|---|
| A. Setup and baseline check | 10 min | Baseline reproduced |
| B. Insert the planner | 15 min | Final controller in `mariokart.py`, reproduces 92.64 s |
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
python mariokart.py --track 1 --controller baseline --no-animate
python mariokart.py --track 2 --controller baseline --no-animate
python mariokart.py --track 3 --controller baseline --no-animate
```

Expected: 29.44 s, 33.82 s, 33.32 s. If these do not match, stop and check your environment before going further.

Do not run `test_mariokart.py` now. It rewrites the tracked `trajectories.png`.

## 4. Block B: insert the planner (15 min)

The controller samples centreline curvature every 0.5 m and converts it to a corner speed limit. A forward pass limits acceleration. A backward pass lowers the approach speed where braking is needed. The controller caches the resulting profile and looks 4 m ahead for both steering and speed.

Keep the [template](templates/planner_block.py) for reference only. Its module-level definitions fall outside the permitted function. The implementation uses local calculations and function defaults instead.

Then check:

```bash
python mariokart.py --track 1 --no-animate   # expect 28.86 s
python mariokart.py --track 2 --no-animate   # expect 31.76 s
python mariokart.py --track 3 --no-animate   # expect 32.02 s
```

**Checkpoint:** 92.64 s total, all three laps valid. See the progress log above.

## 5. Block C: DOE stage 1, lateral budget and braking (15 min)

**Why:** the two most sensitive parameters are the lateral acceleration budget (`a_lat_max`), which sets corner speed, and the braking deceleration (`a_dec`), which sets how early the kart brakes.

**Run:** `python -m experiments.doe`. The grid is already set to 4 × 2 = 8 runs. It takes about 10 seconds. It writes `experiments/doe_results.csv`.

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

**Reproduce.** Run this Python snippet in the course environment from the repo root. It prints the two settings, three lap times, total, three excursions, margin and validity without changing the Block C grid.

```python
import mariokart as mk
from functools import partial
from itertools import product

for budget, preview in product((7, 8), (3, 4, 5, 6)):
    ctl = partial(mk.time_optimal_controller, a_lat_max=budget, look_ahead=preview,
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

**Reproduce** in the course environment. The first three commands use the default controller. The last regenerates the figure.

```bash
python mariokart.py --track 1 --no-animate
python mariokart.py --track 2 --no-animate
python mariokart.py --track 3 --no-animate
python -m experiments.plot_results
```

The following diagnostic runs in memory from the repository root.

```python
import numpy as np
import mariokart as mk

for i in (1, 2, 3):
    splits = []
    for ctl in (mk.baseline_controller, mk.time_optimal_controller):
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

## Working report draft

### Approach

We minimised the sum of three lap times subject to a 4 m track half-width and bounded inputs. The supplied baseline targets 12 m/s with 6 m steering preview. Our controller keeps the same heading-error feedback law but uses a 4 m preview and varies target speed along the centreline. It receives the same geometric inputs on every circuit and never branches on circuit identity.

Every 0.5 m, the planner uses the approximation $a_y = v^2 |\kappa|$ to set a local speed ceiling of $\sqrt{a_{lat}/|\kappa|}$, capped at 20 m/s on straights and gentle bends. A local limit alone cannot tell the kart when to brake. Using $v_{i+1}^2 = v_i^2 + 2a\Delta s$, a forward pass bounds the speed reachable under acceleration and a backward pass limits entry speed so the next corner is reachable under braking. The planner starts from rest, processes two laps and uses the second lap as its reference.

At each 0.02 s step the controller reads the reference 4 m ahead. It multiplies speed error by 2 and clips acceleration to −6 through +4 m/s². Steering is twice the wrapped heading error, clipped to ±25°.

Unit 9, lecture slides “A. Time-optimal path following”, separates a fixed geometric path from its timing. With squared path speed $b(s)=\dot{s}^2$, tangential acceleration is $b'(s)/2$ and lateral acceleration magnitude is $|\kappa(s)|b(s)$. Our forward and backward bounds approximate the first relation on a distance grid. The curvature cap uses the second. The companion notebook `A_9_TimeOptimalPathSpeed.ipynb.pdf` uses dynamic programming for a rest-to-rest example. Our two passes generate a reference for a moving finish, and steering feedback can depart from the centreline. We therefore claim no global optimum for the kart.

The speed calculation uses a simplified longitudinal model. Following the verification principle in Unit 9 notes (p. 7, discussion of Fig. 3), we evaluate the resulting feedback controller in the supplied nonlinear simulator. This matters because the speed calculation alone cannot establish that the kart stays inside the track.

### Final results

| Circuit | Baseline (s) | Planner (s) | Saved (s) | Baseline excursion (m) | Planner excursion (m) |
|---|---:|---:|---:|---:|---:|
| 1 | 29.44 | 28.86 | 0.58 | 3.56 | 3.28 |
| 2 | 33.82 | 31.76 | 2.06 | 3.64 | 3.41 |
| 3 | 33.32 | 32.02 | 1.30 | 3.65 | 3.76 |
| **Total time / worst excursion** | **96.58** | **92.64** | **3.94** | **3.65** | **3.76** |

All six laps finished on track. The planner reduced total time by 4.08%. Circuit 2 contributed 2.06 s, just over half the gain, while reducing peak excursion by 0.23 m. Circuit 3 was the limiting case. Its peak excursion rose by 0.11 m, leaving 0.24 m clearance. Both steering preview and speed control changed from baseline, so the comparison cannot isolate their individual contributions.

![Trajectories and longitudinal speed versus time for the baseline and planner](../figures/results.png)

*Figure 1. The top row compares paths against the black track boundaries. The lower row shows longitudinal speed against elapsed time. Red denotes the planner and grey the baseline.*

The early speed peak on circuit 2 reached 19.89 m/s, compared with a baseline peak of 12.09 m/s. Comparing the cars at equal centreline distances showed that the planner gained 1.78 s in the first quarter and lost 0.18 s in the second. On circuit 1 it recovered a 0.32 s opening deficit by gaining 0.82 s in the second quarter. Circuit 3 improved in every quarter despite having the smallest boundary margin.

All 4,635 planner commands satisfied the input bounds. Steering ranged from −22.12° to 18.70°. Acceleration reached both limits, −6 and +4 m/s². The simulator measured a maximum excursion of 3.7554 m, leaving 0.2446 m at the closest sampled point.

### Parameter choice and limitations

We tested four lateral budgets (7.0 to 8.5 m/s² in steps of 0.5) and two braking magnitudes (5 and 6 m/s²). Seven configurations stayed on track. Six retained our additional 0.20 m reserve. Among these, the pairing of 8.0 and 6.0 m/s² gave the lowest total. Relaxing the reserve to accept 0.03 m clearance would save only 0.08 s. The reserve is a selection rule and gives no guarantee under disturbances.

The lateral budget is a tuning parameter. The kart can cut corners under steering feedback, so its actual path curvature may differ from centreline curvature. The sweep compares a finite set of settings on the same three circuits used for evaluation. It establishes neither global optimality nor performance on unseen tracks.

### Steering preview

We varied steering preview from 3 to 6 m in 1 m increments at lateral budgets of 7 and 8 m/s², holding speed preview at 4 m. At 8 m/s², the gain from increasing steering preview from 3 to 4 m came entirely from circuit 2. Its 0.32 s improvement outweighed a combined 0.04 s loss on the other circuits. Minimum clearance fell from 0.80 to 0.24 m. A 5 m preview produced a faster valid total of 92.30 s but left only 0.05 m clearance. At 6 m, two circuits exceeded the boundary. All four settings at 7 m/s² met the reserve, but their best total was 93.12 s. We therefore retained 4 m at 8 m/s² for a total of 92.64 s.

### Reproduction

Use controller revision `04f1ae6` and the environment in `environment.yaml`. Activate `4sc000-mariokart`. For each track number 1, 2 and 3, run `python mariokart.py --track 1 --controller baseline --no-animate` and repeat with `--controller time_optimal`, substituting the track number. The Block C grid is in `doe.py` at that revision. Running the script normally also writes a CSV. The Block D snippet in `notes/assignment-runbook.md` reproduces the steering sweep.

### Before transferring to REPORT.md

- [x] D — steering comparison and choice documented.
- [x] E — verified command limits and track clearance, inspected the figure and measured gains by quarter.
- [ ] F — reconcile the tables with the final run, include the figure and revision, then transfer the verified sections to `REPORT.md`.

## 9. Block G: video (40 min)

Target 3 minutes, which leaves margin under the 4-minute limit. Record the screen while you talk. Show the figure, not the code, except for one slide of the speed-limit formula.

| Time | Slide | What to say |
|---|---|---|
| 0:00–0:20 | Problem | Three circuits, one controller, minimum lap time, track and input limits. |
| 0:20–1:00 | Method | Curvature gives a speed limit. A forward pass for acceleration and a backward pass for braking. Pure-pursuit steering. Show the formula. |
| 1:00–1:40 | Results | Show `figures/results.png`. Read the total: 92.64 s against the baseline's 96.58 s. |
| 1:40–2:20 | Experiments | Show the stage-1 table. At 8.5 m/s², neither braking setting met our margin. Show the stage-2 table: look-ahead sets the excursion. |
| 2:20–2:50 | Justification and limits | Explain Unit 9 fixed-path timing, squared speed and verification in the nonlinear simulator. Limits: linear tyre, no grip cap, no racing line. |
| 2:50–3:00 | Close | Summary and the next step (collocation or iLQR). |

Export as MP4 under 4 minutes and upload to Canvas.

## 10. Block H: final checks (15 min)

- `git status`: you should see only the intended changes. `trajectories.png` should be unchanged, since you did not run `test_mariokart.py`.
- Run the three CLI commands from Block E once more. Same numbers.
- Check the submission contains the function and video. Confirm the uploaded function matches the validated version.
- Check that `REPORT.md` contains the final table.

## 11. Rules that keep you on time

- Do not try racing-line optimisation (Step 6 of the old plan) unless blocks A–H are done with more than 30 minutes spare. It is the only way to beat 92.64 s, and it is not needed for a complete submission.
- The planner is deterministic. You do not need repeat runs. A single run per setting is enough.
- Do not edit anything except `time_optimal_controller` and its constants in `mariokart.py`. The rubric penalises simulator changes.
- If a DOE result does not match this note, stop and compare your code with `notes/templates/planner_block.py` before continuing.

## 12. Files this plan uses

| File | Role |
|---|---|
| `notes/templates/planner_block.py` | Historical planner template only |
| `experiments/doe.py` | Design-of-experiments sweep (Blocks C, D) |
| `experiments/plot_results.py` | Figure for the report and video (Block E) |
| `REPORT.md` | Report (Block F) |
| `notes/course-index.md` | Course material index |
| `notes/course-methodology-context.md` | Method justification |
