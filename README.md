# Mario Kart challenge · 4SC000

One controller drives all three circuits in **86.26 s**, saving 10.32 s against the supplied baseline. The largest measured excursion is 2.4907 m against a 4 m limit.

[Assignment brief](reference/Project1_MarioKart_Challenge.pdf) · [Experiment log](notes/refactor-01-revisiting-the-doe.md) · [Submission checklist](notes/assignment-runbook.md) · [Technical report](REPORT.md) · [PDF](mariokart-henrique/REPORT.pdf)

## Run and edit

[mariokart-henrique/](mariokart-henrique/) contains the complete runnable project. Edit [mariokart-henrique/time_optimal_controller.py](mariokart-henrique/time_optimal_controller.py) and run `python mariokart-henrique/time_optimal_controller.py` from the root. Keep the course simulator unchanged.
See the [run instructions](mariokart-henrique/README.md) for environment setup and lap commands.
After recording, add `mariokart-henrique/presentation.mp4` locally and zip the folder manually.

| Circuit | Baseline (s) | Planner (s) |
|---|---:|---:|
| 1 | 29.44 | 26.68 |
| 2 | 33.82 | 29.74 |
| 3 | 33.32 | 29.84 |

The selected Experiment 10 controller uses a 1.3 m offset amplitude,
2.5 m steering preview and 7.5 m speed preview. It runs without the DOE
or saved CSVs. The report and [comparison figure](figures/results.png)
compare the baseline, initial speed plan and selected controller.

## Experiments and generated files

Start with [doe.py](mariokart-henrique/doe.py) to review the eleven experiments in order.
Change the factor levels in the corresponding experiment function. Shared simulation
checks, ranking and CSV output live in [doe_utils.py](mariokart-henrique/doe_utils.py).
The standalone controller builds the planning line and speed profile.
Keep both files in the hand-in. Run the commands below from the root.

The DOE creates `mariokart-henrique/output-experiments/` automatically.
Run `python -B mariokart-henrique/doe.py --all` before packaging to refresh
all eleven CSVs. Include this local folder in the manual ZIP. Git ignores it,
so a fresh clone needs the replay to populate it. Exclude `__pycache__/`.
The `-B` option prevents new bytecode files during the run.

| Command | Output |
|---|---|
| `python mariokart-henrique/doe.py --experiment_1` | Six reference cases, no CSV |
| `python mariokart-henrique/doe.py --experiment_2` | `experiment_2.csv` for the braking sweep |
| `python mariokart-henrique/doe.py --experiment_3` | `experiment_3.csv` for the 36-setting comparison |
| `python mariokart-henrique/doe.py --experiment_4` | `experiment_4.csv` for fixed and adaptive preview |
| `python mariokart-henrique/doe.py --experiment_5` | `experiment_5.csv` for matched planning lines |
| `python mariokart-henrique/doe.py --experiment_6` | `experiment_6a.csv` and `experiment_6b.csv` |
| `python mariokart-henrique/doe.py --experiment_7` | `experiment_7.csv` |
| `python mariokart-henrique/doe.py --experiment_8` | `experiment_8.csv` |
| `python mariokart-henrique/doe.py --experiment_9` | `experiment_9.csv` for the P, PI and PID speed comparison |
| `python mariokart-henrique/doe.py --experiment_10` | `experiment_10.csv` for the final preview comparison |
| `python mariokart-henrique/doe.py --experiment_11` | `experiment_11.csv` for the matched spatial grids |
| `python mariokart-henrique/doe.py --all` | All eleven experiments with concise findings and a final comparison |
| `PYTHONPATH=mariokart-henrique python -m experiments.controller_figures` | Circuits, feedback, DOE workflow, steering, offset and speed planning figures in `figures/` |
| `PYTHONPATH=mariokart-henrique python -m experiments.plot_results` | Trajectory, clearance, planning line and spatial grid figures in `figures/` |
| `PYTHONPATH=mariokart-henrique python -m experiments.make_track_figures --combined` | Track PDFs and MATLAB geometry exports in `figures/` |
| `(cd figures && python ../mariokart-henrique/test_mariokart.py)` | Geometry checks, supplied baseline and stub and `figures/trajectories.png` |

The [runbook](notes/assignment-runbook.md) includes the steering sweep and command-limit checks. The supplied test writes to its working directory. Use `figures/results.png` for the submitted controller comparison.

## Rebuild the report

Save `REPORT.md` in Obsidian. From the repository root, run

```sh
sh build-report.sh
```

Use `<!-- pagebreak -->` on its own line for a PDF page break. The script substitutes the local date for `{{BUILD_DATE}}` during rendering and writes only `mariokart-henrique/REPORT.pdf`. It uses Pandoc and XeLaTeX (MacTeX). Editing either README requires no rebuild. The script sets the margins, teal headings, running headers, page breaks and page numbers.
