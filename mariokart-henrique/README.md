# 4SC000 · Assignment 1 · Mario Kart

The submitted controller is [time_optimal_controller.py](time_optimal_controller.py).
It passes the function directly to the supplied simulator. The course files
`mariokart.py`, `tracks.py` and `test_mariokart.py` are unchanged.

## Run all three circuits

From this folder, create the environment once, then activate it and run the controller.

```bash
conda env create -f environment.yaml
conda activate 4sc000-mariokart
python time_optimal_controller.py
```

| Circuit | Lap time | Maximum excursion |
| ------- | -------: | ----------------: |
| 1       |  26.68 s |            1.95 m |
| 2       |  29.74 s |            2.21 m |
| 3       |  29.84 s |            2.49 m |

All three laps finish within the 4 m boundary. The total is **86.26 s**,
10.32 s faster than the 96.58 s baseline. Circuit 3 sets the minimum
clearance of 1.509 m. The controller runs with the two supplied Python
modules and their dependencies. It reads no experiment files.

The selected Experiment 10 policy plans a line with a 1.3 m offset
amplitude. It steers towards a point 2.5 m ahead and tracks the speed
planned 7.5 m ahead. The dimensionless steering gain is 5 and the speed
gain is 4 s⁻¹. The speed plan uses a 0.5 m grid, a 9.5 m/s² lateral budget, 6 m/s² planned braking and no
global speed ceiling. All three circuits use these same settings.

[REPORT.pdf](REPORT.pdf) explains the eleven experiments in Section 4, compares results in Section 5 and verifies the selected controller in Section 6. Appendix A covers reproduction. Appendix B lists the factor levels and counts for 553 evaluations. Appendix C describes AI assistance and implementation checks.

## Replay the investigation

Open [doe.py](doe.py) to follow the investigation. Each numbered function
states a hypothesis, runs the comparison and interprets the measured results.
[doe_utils.py](doe_utils.py) contains the reference checks, simulation loop,
feedback comparisons, ranking and CSV output. The controller itself
constructs the planning line and computes the steering and speed targets.

From this folder with the environment active, start with `python doe.py --experiment_1`
for a quick verification. For the complete investigation, run

```bash
python doe.py --all
```

Allow roughly six minutes. The full replay prints progress and findings.
Run an individual experiment for its hypothesis and detailed results. The
final table compares total time and minimum clearance across all three
circuits. Savings use the measured baseline. Experiments 2–11 replace
their respective CSV files in `output-experiments/` beside this script.
The runner creates the directory if needed. No CSV is required as input.

For a quick check without rerunning the simulations, open
`output-experiments/experiment_10.csv`. The first row contains the fastest
valid setting. Compare it with the row where `straight_m` and `speed_look`
both equal 4 and `a_lat_max` equals 9.5. The `margin_m` column uses metres.
The last row shows why a run failed. To compare a fresh replay against the
supplied results, run it in a second copy of the folder.

| Run individually | Question |
|---|---|
| `python doe.py --experiment_1` | Can a higher constant target stay on track? |
| `python doe.py --experiment_2` | What does an extra 20 cm reserve cost? |
| `python doe.py --experiment_3` | Does removing the ceiling help at every preview distance? |
| `python doe.py --experiment_4` | Does variable preview help at a matched speed budget? |
| `python doe.py --experiment_5` | Do both steering strategies benefit from a different line? |
| `python doe.py --experiment_6` | How much time comes from planning and how much from feedback tuning? |
| `python doe.py --experiment_7` | Does the path offset change which lateral budgets are feasible? |
| `python doe.py --experiment_8` | Can the planner dispense with its corner-speed rule? |
| `python doe.py --experiment_9` | Does the speed loop benefit from integral or derivative action? |
| `python doe.py --experiment_10` | Should steering and speed use different preview distances after tuning? |
| `python doe.py --experiment_11` | Does placing more planning points in slow bends reduce time? |

The sweeps leave the controller defaults unchanged. To isolate one factor, compare
rows with the other settings held constant. For example, at 8 m/s² the
best fixed and adaptive previews took 92.20 and 92.12 s respectively.
The 91.96 s adaptive run also changed the budget to 8.25 m/s².

### Experiment 1 — Verify reference cases

Run `python doe.py --experiment_1` to check six configurations without writing a CSV.
The baseline tracks a constant 12 m/s. The starter is the supplied
bend-aware controller. The three preview rows use the same curvature-based
speed planner with an 8 m/s² lateral budget and 6 m/s² planned braking.

| Steering preview | Speed ceiling | Purpose |
|---|---|---|
| 4 m | 20 m/s | Initial design selected with a 0.20 m clearance reserve (92.64 s) |
| 5 m | None | Tests longer preview and removal of the ceiling together (92.20 s) |
| 6 m | 20 m/s | Crosses the boundary on circuits 2 and 3 |

The last case raises the baseline target to 12.5 m/s and crosses the
boundary on circuit 2. Both deliberately invalid cases
must fail on the expected circuits. The command exits with an error if
the lap times, validity or winning configuration change unexpectedly.

### Experiment 2 — Reproduce the braking experiment

Run `python doe.py --experiment_2`.
It compares four lateral acceleration
budgets with two braking settings on all three circuits (24 laps). It prints
the results and replaces `experiment_2.csv`.

The fastest on-track row takes 92.56 s with 0.03 m clearance. Requiring
an extra 0.20 m of clearance selects the 92.64 s initial design.
The CSV records the settings, lap times, unrounded clearance and any failure
reason. A feasible run must finish all three laps within the track and
command limits. The additional reserve is excluded from that check.

### Experiment 3 — Compare steering preview and speed limits

Run `python doe.py --experiment_3` to test 36 settings on all three circuits.
The sweep combines six steering previews (1.5, 3, 4, 5, 6 and 8 m), three
lateral acceleration budgets (7, 8 and 8.5 m/s²) and two speed ceilings
(20 m/s or uncapped, recorded as `inf`). Curvature and braking still limit
the planned speed in both cases.

The command prints the fastest feasible settings and replaces `experiment_3.csv`. Each row includes the three lap times and maximum
centreline excursions. Failed settings appear after all feasible settings.
The fastest of 21 feasible settings took 92.20 s with 5 m preview, an
8 m/s² budget and no ceiling. Running the sweep leaves the defaults unchanged.

### Experiment 4 — Compare fixed and adaptive steering

Run `python doe.py --experiment_4` to replace `experiment_4.csv` and print the
fastest valid settings in each group. Allow about a minute for 252 laps.
Each group tests seven policies at each of six lateral acceleration budgets
without a speed ceiling. The speed preview stays at 4 m.

At each update, unsigned centreline curvature k (1/m) sets the steering
preview in metres to `bend_m + (straight_m - bend_m) / (1 + k / 0.05)`.
Equal endpoints give fixed preview. A 20 m radius gives the midpoint.
The best fixed run took 92.20 s and the best adaptive run took 91.96 s.
These experimental settings apply only inside the sweep.

### Experiment 5 — Compare planning lines

Run `python doe.py --experiment_5` to replace `experiment_5.csv` (48 settings, 144 laps).
Each of four steering and speed configurations uses the same twelve offset
amplitudes. Compare rows with matching `straight_m`, `bend_m` and `a_lat_max`.
Zero reproduces the centreline. Positive amplitudes shift the target towards
the inside of a bend near a curvature peak and towards the outside on its
approaches and exits. Negative amplitudes reverse this pattern.

The planner uses the new line for steering and speed. The simulator still
measures progress and clearance against the original centreline. The
`offset_m` setting bounds the planned shift. The kart can deviate further.
With fixed 4 m preview and an 8.25 m/s² lateral budget, a 1 m amplitude
reduced the total from 92.42 to 89.18 s. This is an experimental result.

### Experiment 6 — Planning and feedback refinement

Run `python doe.py --experiment_6` from this folder. Both parts use fixed
4 m preview and adaptive 6 m to 4 m preview. Each configuration drives all
three circuits. Allow about two minutes for 170 evaluations (510 laps).
The tables list each fastest setting and any ties. Kδ is the steering gain
and Kv the speed gain in s⁻¹. The CSVs include individual laps and failures.

1. **Planning** replaces `experiment_6a.csv`. With both gains at 2, test three
   offset amplitudes, three lateral budgets, two speed previews and two
   braking magnitudes per steering strategy. This includes the two previous
   winners as controls.
2. **Feedback** replaces `experiment_6b.csv`. Keep the fastest valid plan for
   each strategy. Cross seven steering gains with seven speed gains (s⁻¹).
   The pair (2, 2) repeats the first part's winner for each strategy.

The second comparison measures feedback gains on the two selected plans.
Other plans might rank differently after tuning. The reported savings are
relative to each strategy's own Experiment 5 result.

| Preview | Experiment 5 | After planning | After gain tuning |
|---|---:|---:|---:|
| Fixed | 89.18 s | 88.66 s | 87.36 s |
| Adaptive | 89.32 s | 89.24 s | 87.78 s |

Both strategies produced ties. The terminal prints each tied setting and
the summary lists the first in grid order. The fastest fixed runs used
steering gain 5 and speed gains 4 or 5 s⁻¹. Their minimum clearances were
15.22 and 12.94 cm respectively. These experiments leave the submitted
controller defaults unchanged.

### Experiment 7 — Path amplitude and the lateral budget

Run `python doe.py --experiment_7` to replace `experiment_7.csv` (36 laps).
Experiment 6 reached the highest tested lateral budget with fixed preview.
Keep the 4 m steering and speed previews and extend the budget from 9 to
9.5 and 10 m/s². Test both 1 and 1.2 m amplitudes at the original (2, 2)
and tuned (5, 4) gain pairs. The 1.2 m plan was slower at 9 m/s² with
the original gains, so it was skipped in the earlier feedback sweep.

At 9.5 m/s² the 1 m amplitude failed on Circuit 3. Increasing it to 1.2 m
produced a valid 87.20 s total with tuned gains. Neither amplitude passed
at 10 m/s². These results apply to the tested settings on the three circuits.

### Experiment 8 — Is curvature-based speed limiting necessary?

Run `python doe.py --experiment_8` to replace `experiment_8.csv` (57 laps).
The Experiment 7 control uses 1.2 m amplitude and gains (5, 4). Find the
row with `a_lat_max=inf` to see what happens when the same plan loses its
curvature-based speed limits. With no global speed ceiling either, the
backward pass has no lower corner speeds to brake for. All three laps
leave the track. The simulator still applies the original 4 m boundary.

The remaining 18 rows include the control. They cross three amplitudes
(1.1, 1.2, 1.3 m), three lateral budgets (9.25, 9.5, 9.75 m/s²) and two
speed gains (4, 5 s⁻¹). Three settings tie at 87.20 s. For this comparison
the summary displays the tied row with the most clearance, 7.78 cm.
Clearance only breaks ties. It imposes no extra feasibility threshold.

### Experiment 9 — Speed feedback with P, PI and PID

Run `python doe.py --experiment_9` to replace `experiment_9.csv` (126 laps).
Keep the 1.3 m amplitude, 9.5 m/s² lateral budget, fixed 4 m steering
preview and steering gain 5 from Experiment 8. Only speed feedback changes.
The simulator limits the commanded acceleration to −6 through +4 m/s².

| Step | Settings and rationale | Valid | Best total | Clearance |
|---|---|---:|---:|---:|
| P | Extend the earlier range to 1, 2, 4, 6, 8 and 12 s⁻¹, retaining the reference gain 4 | 4/6 | 87.20 s | 7.78 cm |
| PI | At each P gain, try 1 and 3 s of sustained error to build an integral term equal to P | 5/12 | 87.24 s | 6.15 cm |
| PID | At each PI setting, try derivative times of one and three simulator steps | 2/24 | 87.22 s | 1.05 cm |

The CSV records the parallel gains Kp, Ki = Kp/Ti and Kd = Kp × Td.
Each lap starts with fresh state. Integration pauses when the error would
drive an already saturated command further into saturation. The derivative
uses measured speed with a 0.08 s filter to avoid reacting directly to
reference changes. The final acceleration command is clipped in the controller.

`speed_mae_mps` measures mean absolute preview-speed error and
`saturated_pct` counts the percentage of updates at either acceleration
limit, pooled over all three laps including launch. These diagnostics
help interpret the result. The ranking still uses valid three-lap time.

### Experiment 10 — Steering and speed preview after tuning

Run `python doe.py --experiment_10` to replace `experiment_10.csv` (393 laps).
Keep the 1.3 m offset and proportional gains (5, 4). Cross six fixed
steering previews, seven speed previews and three lateral budgets. The
first 126 rows evaluated include the 4 m / 4 m reference. Five extra
comparisons probe gaps around the initial winner. The CSV is sorted by
feasibility and total time. The column `steer_limit_pct` measures how
often the steering command reaches either limit across all three laps.

| Steering (m) | Speed (m) | Total (s) | Clearance (cm) | Steering at limit |
|---:|---:|---:|---:|---:|
| 4 | 4 | 87.20 | 7.78 | 2.0% |
| 2.5 | 8 | 86.28 | 159.20 | 9.4% |
| 2.5 | 7.5 | 86.26 | 150.93 | 9.2% |

All three rows use a 9.5 m/s² lateral budget. The last two differ by one
simulator step. The 86.26 s result is the fastest feasible setting tested.
The standalone controller uses this setting by default.

### Experiment 11 — Spatial grid sensitivity

Run `python doe.py --experiment_11` to replace `experiment_11.csv` (nine laps).
The original grid reproduces Experiment 3 at 92.20 s. The uniform and
adaptive grids share the same point counts and closing interval treatment.
Both take 92.24 s. The minimum clearances are 4.64 and 7.70 cm respectively.
This comparison uses the centreline. The selected Experiment 10 controller
keeps its original fixed spacing.

## Verify with a fresh course simulator

Replace only the original `time_optimal_controller` function in `mariokart.py`
with the function of the same name from the submission. The simulator already
provides the imports. Leave out the final `if __name__ == "__main__"` block.

In that separate course copy, run `python mariokart.py --track 1 --controller time_optimal --no-animate`
and repeat with tracks 2 and 3. Keep the original files in this folder
unchanged because Experiment 1 uses the supplied starter as a reference.

Running the unmodified `mariokart.py` or `test_mariokart.py` directly uses
the original course controllers, including the starter implementation.
