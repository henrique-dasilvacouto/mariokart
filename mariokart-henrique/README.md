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

## Verify reference cases

Run `python doe.py --check` to check six configurations without writing files.
The four valid cases include the reported controller and an exploratory
uncapped 5 m preview variant (92.20 s). Two deliberately invalid cases
must fail on the expected circuits. The command exits with an error if
the lap times, validity or winning configuration change unexpectedly.

## Reproduce the braking experiment

Run `python doe.py` from this folder. It compares four lateral acceleration
budgets with two braking settings on all three circuits (24 laps). It prints
the results and replaces `doe_results.csv` beside the script.

The fastest on-track row takes 92.56 s with 0.03 m clearance. The report
uses a further 0.20 m reserve, which selects the 92.64 s configuration.
The CSV records the settings, lap times, unrounded clearance and any failure
reason. A feasible run must finish all three laps within the track and
command limits. The additional reserve is excluded from that check.

## Verify with a fresh course simulator

Replace only the original `time_optimal_controller` function in `mariokart.py`
with the function of the same name from the submission. The simulator already
provides the imports. Leave out the final `if __name__ == "__main__"` block.

Running the unmodified `mariokart.py` or `test_mariokart.py` directly uses
the original course controllers, including the starter implementation.
