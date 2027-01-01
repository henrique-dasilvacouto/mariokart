"""Figures for the video and the report. Run PYTHONPATH=mariokart-henrique python -m experiments.plot_results from the repo root.

Writes figures/results.png: for each circuit, the track with the
planner trajectory in red (top row), and the speed profile against
elapsed time (bottom row). Baseline is shown for comparison.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mariokart as mk
from time_optimal_controller import time_optimal_controller
import tracks


def logged(controller):
    """Wrap a controller so every call's speed is recorded in `speeds`."""
    speeds = []

    def wrapper(state, *args, **kwargs):
        speeds.append(float(state[3]))
        return controller(state, *args, **kwargs)
    return wrapper, speeds


def main():
    os.makedirs("figures", exist_ok=True)
    fig, axes = plt.subplots(2, 3, figsize=(15, 8))
    for col, k in enumerate((1, 2, 3)):
        planner, v_planner = logged(time_optimal_controller)
        baseline, v_base = logged(mk.baseline_controller)
        tr = mk.simulate(k, planner, animate=False)
        base = mk.simulate(k, baseline, animate=False)
        tx, ty = tracks.centerline(k)
        lx, ly, rx, ry = tracks.boundaries(tx, ty)

        ax = axes[0, col]
        ax.fill(np.concatenate([lx, rx[::-1]]), np.concatenate([ly, ry[::-1]]), color="0.9", lw=0)
        ax.plot(lx, ly, "k", lw=1.2)
        ax.plot(rx, ry, "k", lw=1.2)
        ax.plot(tx, ty, "--", color="0.6", lw=0.8)
        ax.plot(base["traj"][:, 0], base["traj"][:, 1], color="0.5", lw=1.2,
                label=f"baseline {base['lap_time']:.2f} s")
        ax.plot(tr["traj"][:, 0], tr["traj"][:, 1], color="tab:red", lw=1.8,
                label=f"planner {tr['lap_time']:.2f} s")
        ax.set_aspect("equal")
        ax.set_title(f"{tracks.NAMES[k]}: max excursion {tr['max_excursion']:.2f} m")
        ax.set_xlabel("X [m]")
        ax.set_ylabel("Y [m]")
        ax.legend(fontsize=8)

        ax2 = axes[1, col]
        t_p = np.arange(len(v_planner)) * mk.DT
        t_b = np.arange(len(v_base)) * mk.DT
        ax2.plot(t_b, v_base, color="0.5", lw=1.2, label="baseline")
        ax2.plot(t_p, v_planner, color="tab:red", lw=1.8, label="planner")
        ax2.set_xlabel("time [s]")
        ax2.set_ylabel("speed [m/s]")
        ax2.set_title(f"{tracks.NAMES[k]}: speed vs time")
        ax2.grid(alpha=0.3)
        ax2.legend(fontsize=8)

    fig.tight_layout()
    fig.savefig("figures/results.png", dpi=150)
    print("wrote figures/results.png")
    plt.close(fig)


if __name__ == "__main__":
    main()
