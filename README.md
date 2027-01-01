# Mario Kart challenge · 4SC000

One controller drives all three circuits in **92.64 s**, saving 3.94 s against the supplied baseline. The largest measured excursion is 3.7554 m against a 4 m limit.

[Assignment brief](reference/Project1_MarioKart_Challenge.pdf) · [Experiment log](notes/assignment-runbook.md) · [Technical report](REPORT.md) · [PDF](mariokart-henrique/REPORT.pdf)

## Run and edit

[mariokart-henrique/](mariokart-henrique/) contains the complete runnable project. Edit [mariokart-henrique/time_optimal_controller.py](mariokart-henrique/time_optimal_controller.py) and run `python mariokart-henrique/time_optimal_controller.py` from the root. Keep the course simulator unchanged.
See the [run instructions](mariokart-henrique/README.md) for environment setup and lap commands.
After recording, add `mariokart-henrique/presentation.mp4` locally and zip the folder manually.

| Circuit | Baseline (s) | Planner (s) |
|---|---:|---:|
| 1 | 29.44 | 28.86 |
| 2 | 33.82 | 31.76 |
| 3 | 33.32 | 32.02 |

![Paths and speeds on all three circuits](figures/results.png)

## Experiments and generated files

Start with [doe.py](mariokart-henrique/doe.py) to review the ten experiments in order.
Change the factor levels in the corresponding experiment function. Shared simulation
checks, path geometry, ranking and CSV output live in [doe_utils.py](mariokart-henrique/doe_utils.py).
Keep both files in the hand-in. Run the commands below from the root.

| Command | Output |
|---|---|
| `python mariokart-henrique/doe.py --experiment_1` | Six reference cases, no files written |
| `python mariokart-henrique/doe.py --experiment_2` | `mariokart-henrique/experiment_2.csv` for the braking sweep |
| `python mariokart-henrique/doe.py --experiment_3` | `mariokart-henrique/experiment_3.csv` for the 36-setting comparison |
| `python mariokart-henrique/doe.py --experiment_4` | `mariokart-henrique/experiment_4.csv` for fixed and adaptive preview |
| `python mariokart-henrique/doe.py --experiment_5` | `mariokart-henrique/experiment_5.csv` for matched planning lines |
| `python mariokart-henrique/doe.py --experiment_6` | `experiment_6a.csv` and `experiment_6b.csv` beside the script |
| `python mariokart-henrique/doe.py --experiment_7` | `experiment_7.csv` beside the script |
| `python mariokart-henrique/doe.py --experiment_8` | `experiment_8.csv` beside the script |
| `python mariokart-henrique/doe.py --experiment_9` | `experiment_9.csv` for the P, PI and PID speed comparison |
| `python mariokart-henrique/doe.py --experiment_10` | `experiment_10.csv` for the final preview comparison |
| `python mariokart-henrique/doe.py --all` | All ten experiments with concise findings and a final comparison |
| `PYTHONPATH=mariokart-henrique python -m experiments.controller_figures` | Steering, offset and speed planning figures in `figures/` |
| `PYTHONPATH=mariokart-henrique python -m experiments.plot_results` | `figures/results.png` |
| `PYTHONPATH=mariokart-henrique python -m experiments.make_track_figures --combined` | Track PDFs and MATLAB geometry exports in `figures/` |
| `(cd figures && python ../mariokart-henrique/test_mariokart.py)` | Geometry checks, supplied baseline and stub and `figures/trajectories.png` |

The [runbook](notes/assignment-runbook.md) includes the steering sweep and command-limit checks. The supplied test writes to its working directory. Use `figures/results.png` for the submitted controller comparison.

## Rebuild the report

Save `REPORT.md` in Obsidian. From the repository root, run

```sh
sh build-report.sh
```

The script substitutes the local date for `{{BUILD_DATE}}` during rendering and writes only `mariokart-henrique/REPORT.pdf`. It uses Pandoc and XeLaTeX (MacTeX). Editing either README requires no rebuild. The script sets the margins, teal headings, running headers, page breaks and page numbers.
