"""Replay three controllers. Run PYTHONPATH=mariokart-henrique python -m experiments.plot_results."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import mariokart as mk
from doe_utils import initial_controller
from time_optimal_controller import time_optimal_controller

INK = "#203849"
TEAL = "#007572"
ORANGE = "#c64c19"
RUNS = [
    ("Baseline", mk.baseline_controller, "#626576", "--"),
    ("Initial plan", initial_controller, ORANGE, ":"),
    ("Selected", time_optimal_controller, TEAL, "-"),
]


def replay(circuit, controller):
    """Align the pre-command speed with the simulator's official progress."""
    samples = []

    def record(state, progress, *args, **kwargs):
        samples.append((progress, state[3]))
        return controller(state, progress, *args, **kwargs)

    result = mk.simulate(circuit, record, animate=False)
    if not result["finished"] or not result["on_track"]:
        raise ValueError(f"Invalid comparison lap on circuit {circuit}")
    return result, np.array(samples)


def draw_track(ax, track):
    edges = mk.tracks.boundaries(track["tx"], track["ty"])
    for x, y in (edges[:2], edges[2:]):
        ax.plot(x, y, color=INK, lw=0.9)
    ax.set_aspect("equal")


def detail(track, trajectory, planned):
    """Centre the C3 view on the largest official excursion."""
    def distance(point):
        _, nearest = mk.project_to_track(point, track["s_dist"], track["waypts"])
        return np.linalg.norm(point - nearest)

    x, y = max(trajectory, key=distance)
    fig, ax = plt.subplots(figsize=(9, 3.8))
    draw_track(ax, track)
    ax.plot(*track["waypts"].T, "--", color="#647989", label="Official centreline")
    ax.plot(*planned.T, color=ORANGE, lw=2, label="Planning line")
    ax.plot(*trajectory.T, color=TEAL, lw=2.4, label="Kart trajectory")
    ax.scatter(x, y, s=48, color=TEAL, zorder=5)
    ax.set(xlim=(x - 27, x + 17), ylim=(y - 10, y + 9), xlabel="X (m)", ylabel="Y (m)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1), ncol=3, frameon=False)
    fig.savefig("figures/clearance.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def main():
    Path("figures").mkdir(exist_ok=True)
    plt.rcParams.update({"font.size": 12, "text.color": INK, "axes.spines.top": False,
                         "axes.spines.right": False})
    fig, axes = plt.subplots(3, 2, figsize=(10, 9), width_ratios=(1, 2.2))
    for circuit, (map_ax, speed_ax) in enumerate(axes, 1):
        track = mk.load_track(circuit)
        draw_track(map_ax, track)
        map_ax.axis("off")
        map_ax.set_title(f"Circuit {circuit}", weight="bold")
        speed_ax.set(xlim=(0, track["length"]), ylim=(0, 25), ylabel="Speed (m/s)")
        speed_ax.grid(alpha=0.18)
        for label, controller, colour, style in RUNS:
            result, samples = replay(circuit, controller)
            print(f"C{circuit} {label}: {result['lap_time']:.2f} s, peak {samples[:, 1].max():.2f} m/s")
            map_ax.plot(*result["traj"].T, style, color=colour, lw=1.2)
            speed_ax.plot(*samples.T, style, color=colour, lw=1.8, label=label)
            if circuit == 3 and controller is time_optimal_controller:
                detail(track, result["traj"], controller._profile["path_points"])
    axes[-1, 1].set_xlabel("Distance along official centreline (m)")
    fig.legend(*axes[0, 1].get_legend_handles_labels(), loc="upper center", ncol=3, frameon=False)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig("figures/results.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
