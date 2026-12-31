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
|---|---:|---:|
| 1 | 28.86 s | 3.28 m |
| 2 | 31.76 s | 3.41 m |
| 3 | 32.02 s | 3.76 m |

All three laps finish within the 4 m boundary. The total is **92.64 s**.
See [REPORT.pdf](REPORT.pdf) for the method and experimental results.

## Verify with a fresh course simulator

Replace only the original `time_optimal_controller` function in `mariokart.py`
with the function of the same name from the submission. The simulator already
provides the imports. Leave out the final `if __name__ == "__main__"` block.

Running the unmodified `mariokart.py` or `test_mariokart.py` directly uses
the original course controllers, including the starter implementation.
