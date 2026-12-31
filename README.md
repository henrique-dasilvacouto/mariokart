# Mario Kart challenge · 4SC000

One controller drives all three circuits in **92.64 s**, saving 3.94 s against the supplied baseline. The largest measured excursion is 3.7554 m against a 4 m limit.

[Assignment brief](reference/Project1_MarioKart_Challenge.pdf) · [Experiment log](notes/assignment-runbook.md) · [Report draft](notes/assignment-runbook.md#working-report-draft)

## Reproduce the laps

Run from the repository root. Create the environment once, then activate it for each session.

```bash
conda env create -f environment.yaml
conda activate 4sc000-mariokart
python mariokart.py --track 1 --no-animate
python mariokart.py --track 2 --no-animate
python mariokart.py --track 3 --no-animate
```

Add `--controller baseline` to compare against the supplied controller. Remove `--no-animate` for live playback. The controller lives in [mariokart.py](mariokart.py). [tracks.py](tracks.py) defines the circuit geometry.

| Circuit | Baseline (s) | Planner (s) |
|---|---:|---:|
| 1 | 29.44 | 28.86 |
| 2 | 33.82 | 31.76 |
| 3 | 33.32 | 32.02 |

![Paths and speeds on all three circuits](figures/results.png)

## Experiments and generated files

Run these commands from the root. Each writes or replaces the output listed beside it.

| Command | Output |
|---|---|
| `python -m experiments.doe` | `experiments/doe_results.csv` for the braking sweep |
| `python -m experiments.plot_results` | `figures/results.png` |
| `python -m experiments.make_track_figures --combined` | Track PDFs and MATLAB geometry exports in `figures/` |
| `(cd figures && python ../test_mariokart.py)` | Geometry checks, lap comparisons and `figures/trajectories.png` |

The [runbook](notes/assignment-runbook.md) includes the steering sweep and command-limit checks. The supplied test writes to its working directory. The tracked trajectory image predates the final controller.

## Submission

Prepare the standalone controller and video in `submission/` before uploading to Canvas. MP4 files and the local course backup under `reference/provided-files/` are excluded from Git. Neither is needed to reproduce the laps.
