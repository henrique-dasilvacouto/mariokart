# 2026-11-29 - Mario Kart: 2-3 hour execution plan

Goal: finish the assignment in 2-3 hours of focused work. Everything you need is in this note, the templates in the repo, and the course material linked in [course-index.md](course-index.md). Method justification is in [course-methodology-context.md](course-methodology-context.md).

The deadline is on Canvas (31 Jan 2027 per your course note). This plan targets a single sitting-block, not the deadline.

## 0. What I already tested (so you don't have to)

I ran the planner below on all three circuits in the course conda environment. Results are deterministic, so you should get the same numbers.

| Controller | Circuit 1 | Circuit 2 | Circuit 3 | Total | Worst excursion |
|---|---|---|---|---|---|
| Baseline (given) | 29.44 s | 33.82 s | 33.32 s | 96.58 s | 3.65 m |
| Stub (given) | 35.04 s | 36.06 s | 35.22 s | 106.32 s | 3.65 m |
| **Planner, recommended settings** | **28.86 s** | **31.76 s** | **32.02 s** | **92.64 s** | **3.76 m** |

The planner beats the baseline by about 4%. The lap time is limited by the track boundary, not by speed: when the lateral acceleration budget goes to 8.5 m/s² or higher, circuits 2 and 3 leave the track. Steering look-ahead is what controls how far the kart cuts the corners.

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

**What to do:** open `mariokart.py`. Replace the whole `time_optimal_controller` function (from the line `def time_optimal_controller(` down to the line before `CONTROLLERS = {`) with the contents of [notes/templates/planner_block.py](templates/planner_block.py). The block also contains the new constants and the helper `build_speed_profile`.

Quick way, from the repo root:

```bash
python - <<'EOF'
src = open("mariokart.py").read()
start = src.index("def time_optimal_controller(")
end = src.index("CONTROLLERS = {")
block = open("notes/templates/planner_block.py").read()
open("mariokart.py", "w").write(src[:start] + block + src[end:])
print("inserted")
EOF
```

Then check:

```bash
python mariokart.py --track 1 --no-animate   # expect 28.86 s
python mariokart.py --track 2 --no-animate   # expect 31.76 s
python mariokart.py --track 3 --no-animate   # expect 32.02 s
```

If you get different numbers, check that you pasted the whole block and that `LOOK_AHEAD_STEER = 4.0`.

**Checkpoint:** total = 92.64 s, all three finished and on track. Commit this yourself as "planner v1".

## 5. Block C: DOE stage 1, lateral budget and braking (15 min)

**Why:** the two most sensitive parameters are the lateral acceleration budget (`a_lat_max`), which sets corner speed, and the braking deceleration (`a_dec`), which sets how early the kart brakes.

**Run:** `python doe.py`. The grid is already set to 4 × 2 = 8 runs. It takes about 10 seconds. It writes `doe_results.csv`.

**Decision rule** (use it every time, so the choice is not arbitrary):
1. Discard infeasible rows (laps not finished, or worst excursion over 4 m).
2. Discard rows whose margin is under 0.2 m. This is a safety margin against the boundary.
3. Of what remains, pick the lowest total.

**Results from my run (same code, same grid):**

| a_lat_max | a_dec | Total [s] | Margin [m] | Decision |
|---|---|---|---|---|
| 7.0 | 5.0 | 94.04 | 0.82 | |
| 7.0 | 6.0 | 93.68 | 0.77 | |
| 7.5 | 5.0 | 93.34 | 0.55 | |
| 7.5 | 6.0 | 93.06 | 0.50 | |
| 8.0 | 5.0 | 92.88 | 0.29 | |
| **8.0** | **6.0** | **92.64** | **0.24** | **Winner** |
| 8.5 | 5.0 | 92.56 | 0.03 | Rejected: margin under 0.2 m |
| 8.5 | 6.0 | 92.38 | −0.01 | Rejected: infeasible |

Your run should match these numbers. If it does not, compare your code with the template before doing anything else.

**Output:** a_lat_max = 8.0, a_dec = 6.0 (already the defaults in the block).

## 6. Block D: DOE stage 2, steering look-ahead (15 min)

**Why:** once the speed is set, the steering look-ahead decides how close to the edge the kart cuts corners. It is what limits the excursion.

**Edit** `doe.py`: change `GRID` to the values below, and `FIXED` to `{"look_ahead": 4.0, ...}`, but make `look_ahead` a grid key:

```python
GRID = {
    "a_lat_max": [7.0, 8.0],
    "look_ahead": [3.0, 4.0, 5.0, 6.0],
}
FIXED = {"a_dec": 6.0, "v_top": 20.0, "speed_look": 4.0}
```

Then `python doe.py`. That is 8 runs.

**Results from my run (same code):**

| a_lat_max | look_ahead | Total [s] | Margin [m] | Decision |
|---|---|---|---|---|
| 7.0 | 3.0 | 93.76 | 1.22 | |
| 7.0 | 4.0 | 93.68 | 0.77 | |
| 7.0 | 5.0 | 93.50 | 0.59 | |
| 7.0 | 6.0 | 93.12 | 0.34 | |
| 8.0 | 3.0 | 92.92 | 0.80 | Alternative: more margin |
| **8.0** | **4.0** | **92.64** | **0.24** | **Winner** |
| 8.0 | 5.0 | 92.30 | 0.05 | Rejected: margin under 0.2 m |
| 8.0 | 6.0 | — | — | Rejected: infeasible |

Apply the same decision rule. The winner is a_lat_max = 8.0 and look_ahead = 4.0, which is what the template already has.

**Optional (5 min, skip if short on time):** `speed_look` in {2, 4} and `v_top` in {16, 20}. In my earlier sweep these changed the total by less than 0.5 s, so they are not worth the time.

## 7. Block E: freeze and validate (15 min)

1. Confirm the defaults in `mariokart.py` are the winners:
   - `A_LAT_MAX = 8.0`, `A_DEC = 6.0`, `LOOK_AHEAD_STEER = 4.0`, `V_TOP = 20.0`, `SPEED_LOOK = 4.0`, `PROFILE_DS = 0.5`
2. Run the three circuits from the CLI (no arguments except the track):
   ```bash
   python mariokart.py --track 1 --no-animate
   python mariokart.py --track 2 --no-animate
   python mariokart.py --track 3 --no-animate
   ```
   Expect 28.86, 31.76, 32.02 s, each "finished" and inside the track.
3. Check the input limits. The planner clips steering to ±25° and acceleration to −6…+4 m/s² by design. Confirm by reading `time_optimal_controller`: both `np.clip` calls are there.
4. Make the figure for the report and video:
   ```bash
   python plot_results.py
   ```
   It writes `figures/results.png`: the trajectories against the baseline (top) and the speed against time (bottom).
5. Confirm the figure is correct. The planner trajectories should sit inside the black boundaries.
6. Commit: "planner frozen: 92.64 s". This is the version you report.

**Checkpoint:** the frozen commit reproduces 92.64 s from the CLI.

## 8. Block F: report (30 min)

Fill in `REPORT.md` using the template below. Copy it over the existing file and replace the blanks. The numbers are from Block E.

```markdown
## Approach
Pure-pursuit steering (look-ahead 4 m) plus a speed profile computed from the centreline curvature.
- Corner speed limit: v_max(s) = sqrt(a_lat_max / |kappa(s)|), with a_lat_max = 8.0 m/s².
- Forward pass: speed may grow at up to +4 m/s².
- Backward pass: speed may shrink at up to −6 m/s², so the kart brakes early.
- The profile is built once per centreline from `s_dist` and `waypts` only. The controller never identifies the circuit.
- Speed loop: ax = K_VX · (v_target − vx), clipped to [−6, +4] m/s².
- Method justification: see the methodology notes (U1 backward sweep, U9 section 4 iLQR structure, U9 section 5.2 simulate-to-verify).

## Results
| Circuit | Lap time T_i [s] | Baseline [s] | Max excursion [m] |
|---|---|---|---|
| Circuit 1 | 28.86 | 29.44 | 3.28 |
| Circuit 2 | 31.76 | 33.82 | 3.41 |
| Circuit 3 | 32.02 | 33.32 | 3.76 |
| **Total** | **92.64** | **96.58** | |

All three laps finished and stayed inside the 4 m half-width. Steering and acceleration stayed within their limits.

## Trade-offs and limitations
- Lateral budget: 8.5 m/s² or above puts circuits 2 and 3 outside the track. The steering look-ahead sets how close the kart cuts corners.
- The tyre model is linear with no grip limit, so a_lat_max = 8.0 m/s² is a choice, not a physical result.
- The planner ignores the dynamics when choosing speed. An optimal-control solver (U9 collocation or iLQR) would be the next step.
- No racing-line optimisation: the kart follows the centreline with a fixed look-ahead.

## Reproduce
- Environment: `conda env create -f environment.yaml`, then `conda activate 4sc000-mariokart`.
- Run: `python mariokart.py --track 1 --no-animate` (and tracks 2, 3).
- Sweeps: `python doe.py` with the grids listed in the design-of-experiments table.
- Figures: `python plot_results.py`.
- Controller version: commit "planner frozen: 92.64 s".
```

## 9. Block G: video (40 min)

Target 3 minutes, which leaves margin under the 4-minute limit. Record the screen while you talk. Show the figure, not the code, except for one slide of the speed-limit formula.

| Time | Slide | What to say |
|---|---|---|
| 0:00–0:20 | Problem | Three circuits, one controller, minimum lap time, track and input limits. |
| 0:20–1:00 | Method | Curvature gives a speed limit. A forward pass for acceleration and a backward pass for braking. Pure-pursuit steering. Show the formula. |
| 1:00–1:40 | Results | Show `figures/results.png`. Read the total: 92.64 s against the baseline's 96.58 s. |
| 1:40–2:20 | Experiments | Show the stage-1 table. Lateral budget above 8.5 m/s² leaves the track. Show the stage-2 table: look-ahead sets the excursion. |
| 2:20–2:50 | Justification and limits | Link to course methods (U1 backward sweep, U9 iLQR structure, U9 simulate-to-verify). Limits: linear tyre, no grip cap, no racing line. |
| 2:50–3:00 | Close | Summary and the next step (collocation or iLQR). |

Export as MP4 under 4 minutes and upload to Canvas.

## 10. Block H: final checks (15 min)

- `git status`: you should see only the intended changes. `trajectories.png` should be unchanged, since you did not run `test_mariokart.py`.
- Run the three CLI commands from Block E once more. Same numbers.
- Commit the report, the scripts (`doe.py`, `plot_results.py`), the templates, and the figure, as separate commits.
- Check that `REPORT.md` contains the final table.

## 11. Rules that keep you on time

- Do not try racing-line optimisation (Step 6 of the old plan) unless blocks A–H are done with more than 30 minutes spare. It is the only way to beat 92.64 s, and it is not needed for a complete submission.
- The planner is deterministic. You do not need repeat runs. A single run per setting is enough.
- Do not edit anything except `time_optimal_controller` and its constants in `mariokart.py`. The rubric penalises simulator changes.
- If a DOE result does not match this note, stop and compare your code with `notes/templates/planner_block.py` before continuing.

## 12. Files this plan uses

| File | Role |
|---|---|
| `notes/templates/planner_block.py` | The controller to insert (Block B) |
| `doe.py` | Design-of-experiments sweep (Blocks C, D) |
| `plot_results.py` | Figure for the report and video (Block E) |
| `REPORT.md` | Report (Block F) |
| `notes/course-index.md` | Course material index |
| `notes/course-methodology-context.md` | Method justification |
