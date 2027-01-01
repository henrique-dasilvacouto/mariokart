# Mario Kart — assignment runbook

## Current submission

[Report v2](../mariokart-henrique/REPORT.pdf) · [Experiment decisions](refactor-01-revisiting-the-doe.md) · [Run instructions](../mariokart-henrique/README.md) · [Build instructions](../README.md#rebuild-the-report)

Experiment 10 completed all three circuits in **86.26 s** (26.68, 29.74 and 29.84 s). The [verification record](refactor-01-revisiting-the-doe.md#standalone-controller-verification) covers the selected controller. Report Sections 5 and 6 contain the comparison and track checks.

**Submission check** — [Assignment brief](../reference/Project1_MarioKart_Challenge.pdf), pp. 4–5, specifies the function and a video of at most four minutes on Canvas. The brief does not list a separate report. Video and discussion count for 30%, methodology 30%, performance 25% and code quality and reproducibility 15%. Performance is relative to other submissions.

Course references — [index](course-index.md) and [methodology](course-methodology-context.md).

## Remaining checks

- [ ] Review the revised PDF on the iPad. Rebuild after any edits to REPORT.md.
- [ ] Record the approach and three circuit results. Check the compressed export for legibility, audio and a maximum duration of four minutes.
- [ ] Save the video locally as `mariokart-henrique/presentation.mp4`. Include the eleven CSVs in `output-experiments/`, omit `__pycache__/` and zip the folder manually.
- [ ] Run `python -B time_optimal_controller.py` from the extracted folder and confirm 86.26 s. Check that the PDF and video open.
- [ ] Remove test attachments on Canvas, check the group and both final assignment archives, and confirm the submission receipt by 31 January 2027 at 23:59.

## Archived investigation — 31 December 2026

The measurements below describe the [first report](../reference/REPORT-v1.pdf). The 20 cm reserve, 4 m previews and 92.64 s result belong to that design. Experiment 1 retains the original speed plan as a reference case.

| Circuit | Baseline (s) | Planner (s) | Time saved (s) | Planner excursion (m) |
|---|---:|---:|---:|---:|
| 1 | 29.44 | 28.86 | 0.58 | 3.28 |
| 2 | 33.82 | 31.76 | 2.06 | 3.41 |
| 3 | 33.32 | 32.02 | 1.30 | 3.76 |
| **Total / worst** | **96.58** | **92.64** | **3.94** | **3.76** |

All six laps finished on track. The planner saved **4.08%** overall. Circuit 3 had the smallest margin at **0.24 m**, just 0.04 m above the selection threshold.

### Original checkpoints

- [x] B — committed as `04f1ae6`.
- [x] C — ran all eight settings across three circuits. Six met the 0.20 m margin. Retain the controller defaults of 8.0 m/s² lateral acceleration and 6.0 m/s² braking.
- [x] C — documented in `5cb7a41`.
- [x] D — tested eight steering configurations. Keep 4 m steering preview at 8 m/s² lateral budget.
- [x] D — documented in `0f83817`.
- [x] E — froze controller `04f1ae6` unchanged. All three laps passed. Total 92.64 s.
- [x] E — committed in `a6573f4`. Replacing only the supplied controller in memory reproduced 28.86, 31.76 and 32.02 s, all valid. The rest of `mariokart.py` and all of `tracks.py` matched the supplied Python backup.
- [x] H — the controller refactor preserved all 4,635 command pairs from `c138195`. The submitted function now lives in its own file. The simulator is the unmodified course version.

## Lateral budget and braking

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

## Steering preview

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

## Validation of the initial plan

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

## Constant speed and matched comparisons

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
