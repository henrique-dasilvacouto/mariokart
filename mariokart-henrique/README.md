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
| 1       |  28.86 s |            3.28 m |
| 2       |  31.76 s |            3.41 m |
| 3       |  32.02 s |            3.76 m |

All three laps finish within the 4 m boundary. The total is **92.64 s**.
See [REPORT.pdf](REPORT.pdf) for the method and experimental results.

## Replay the investigation

Open [doe.py](doe.py) to follow the investigation. Each numbered function
states a hypothesis, runs the comparison and interprets the measured results.
[doe_utils.py](doe_utils.py) contains the reference checks, simulation loop,
steering and path calculations, ranking and CSV output. Keep both files
together and run `doe.py`.

From this folder with the environment active, start with `python doe.py --experiment_1`
for a quick verification. For the complete investigation, run

```bash
python doe.py --all
```

Allow roughly two minutes. Each experiment states its hypothesis, runs
the simulations and prints a finding calculated from the results. The
final table compares total time and minimum clearance across all three
circuits. Savings use the measured baseline. Experiments 2–5 replace
their respective CSV files beside the script.

| Run individually | Question |
|---|---|
| `python doe.py --experiment_1` | Can a higher constant target stay on track? |
| `python doe.py --experiment_2` | What does an extra 20 cm reserve cost? |
| `python doe.py --experiment_3` | Does removing the ceiling help at every preview distance? |
| `python doe.py --experiment_4` | Does variable preview help at a matched speed budget? |
| `python doe.py --experiment_5` | Do both steering strategies benefit from a different line? |

The sweeps leave the controller defaults unchanged. To isolate one factor, compare
rows with the other settings held constant. For example, at 8 m/s² the
best fixed and adaptive previews took 92.20 and 92.12 s respectively.
The 91.96 s adaptive run also changed the budget to 8.25 m/s².

### Experiment 1 — Verify reference cases

Run `python doe.py --experiment_1` to check six configurations without writing files.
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
the results and replaces `doe_results.csv` beside the script.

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

The command prints the fastest feasible settings and replaces `doe_pilot.csv`
beside the script. Each row includes the three lap times and maximum
centreline excursions. Failed settings appear after all feasible settings.
The fastest of 21 feasible settings took 92.20 s with 5 m preview, an
8 m/s² budget and no ceiling. Running the sweep leaves the defaults unchanged.

### Experiment 4 — Compare fixed and adaptive steering

Run `python doe.py --experiment_4` to replace `doe_steering.csv` and print the
fastest valid settings in each group. Allow about a minute for 252 laps.
Each group tests seven policies at each of six lateral acceleration budgets
without a speed ceiling. The speed preview stays at 4 m.

At each update, unsigned centreline curvature k (1/m) sets the steering
preview in metres to `bend_m + (straight_m - bend_m) / (1 + k / 0.05)`.
Equal endpoints give fixed preview. A 20 m radius gives the midpoint.
The best fixed run took 92.20 s and the best adaptive run took 91.96 s.
These experimental settings apply only inside the sweep.

### Experiment 5 — Compare planning lines

Run `python doe.py --experiment_5` to replace `doe_path.csv` (48 settings, 144 laps).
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

## Verify with a fresh course simulator

Replace only the original `time_optimal_controller` function in `mariokart.py`
with the function of the same name from the submission. The simulator already
provides the imports. Leave out the final `if __name__ == "__main__"` block.

Running the unmodified `mariokart.py` or `test_mariokart.py` directly uses
the original course controllers, including the starter implementation.
