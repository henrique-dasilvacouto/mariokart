# Mario Kart challenge · 4SC000

One controller drives all three circuits in **92.64 s**, saving 3.94 s against the supplied baseline. The largest measured excursion is 3.7554 m against a 4 m limit.

[Assignment brief](reference/Project1_MarioKart_Challenge.pdf) · [Experiment log](notes/assignment-runbook.md) · [Technical report](REPORT.md) · [PDF](submission/REPORT.pdf)

## Run and edit

[submission/](submission/) contains the complete runnable project. Edit [submission/time_optimal_controller.py](submission/time_optimal_controller.py) and run `python submission/time_optimal_controller.py` from the root. Keep the course simulator unchanged.
See the [run instructions](submission/README.md) for environment setup and lap commands.
After recording, add `submission/presentation.mp4` locally and zip the folder manually.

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
| `PYTHONPATH=submission python -m experiments.doe` | `experiments/doe_results.csv` for the braking sweep |
| `PYTHONPATH=submission python -m experiments.controller_figures` | Steering, offset and speed planning figures in `figures/` |
| `PYTHONPATH=submission python -m experiments.plot_results` | `figures/results.png` |
| `PYTHONPATH=submission python -m experiments.make_track_figures --combined` | Track PDFs and MATLAB geometry exports in `figures/` |
| `(cd figures && python ../submission/test_mariokart.py)` | Geometry checks, supplied baseline and stub and `figures/trajectories.png` |

The [runbook](notes/assignment-runbook.md) includes the steering sweep and command-limit checks. The supplied test writes to its working directory. Use `figures/results.png` for the submitted controller comparison.

## Rebuild the report

Save `REPORT.md` in Obsidian. From the repository root, run

```sh
sh build-report.sh
```

The script substitutes the local date for `{{BUILD_DATE}}` during rendering and writes only `submission/REPORT.pdf`. It uses Pandoc and XeLaTeX (MacTeX). Editing either README requires no rebuild. The script sets the margins, teal headings, running headers, page breaks and page numbers.
