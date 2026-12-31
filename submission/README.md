# 4SC000 · Assignment 1 · Mario Kart

The controller is `time_optimal_controller` in [mariokart.py](mariokart.py).
This is the only function changed in the supplied simulator.

## Reproduce the result

From this directory, create the environment once and run the three laps.

```bash
conda env create -f environment.yaml
conda activate 4sc000-mariokart
python mariokart.py --track 1 --no-animate
python mariokart.py --track 2 --no-animate
python mariokart.py --track 3 --no-animate
```

Expected times are 28.86 s, 31.76 s and 32.02 s, totalling 92.64 s.
Use `--controller baseline` for the supplied reference controller.
The optional `python test_mariokart.py` checks track geometry and writes
`trajectories.png` in the current directory.

The presentation is `presentation.mp4` in the final package. See
`REPORT.pdf` for the derivation, validation and experiment tables.
