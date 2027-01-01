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


def bend_figures():
    """Compare planning targets and sampling points on the same C2 bend."""
    track = mk.load_track(2)
    s, points = track["s_dist"], track["waypts"]
    state = mk.initial_state(track)
    initial_controller(state, 0, s, points, offset_m=1, v_top=np.inf, a_lat_max=8.25)
    line = time_optimal_controller._profile["path_points"]
    fig, ax = plt.subplots(figsize=(9, 3.2))
    draw_track(ax, track)
    ax.plot(*points.T, "--", color="#647989", label="Official centreline")
    ax.plot(*line.T, color=ORANGE, lw=2, label="Planning line")
    for distance, label, xy in [(85, "Outside on entry", (72, 4.8)),
                                (100, "Inside the bend", (88, 8))]:
        target = mk.interp_track(distance, s, line)
        ax.scatter(*target, color=ORANGE)
        ax.annotate(label, target, xy, arrowprops=dict(arrowstyle="->", color=INK),
                    bbox=dict(fc="white", ec="none", pad=1))
    ax.set(xlim=(69, 111), ylim=(-5, 11), xlabel="X (m)", ylabel="Y (m)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1), ncol=2, frameon=False)
    fig.savefig("figures/planning-line.png", dpi=210, bbox_inches="tight")
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for ax, mode, label in zip(axes, ("uniform", "adaptive"),
                               ("Equal distance", "Equal estimated travel time")):
        initial_controller(state, 0, s, points, grid_mode=mode, look_ahead=5, v_top=np.inf)
        grid = time_optimal_controller._profile["grid"]
        draw_track(ax, track)
        ax.plot(*points.T, color="#a5b4bb", lw=1)
        ax.scatter(*mk.interp_track(grid[::3], s, points).T, color=TEAL, s=13)
        ax.set(xlim=(79, 110), ylim=(-5, 20), title=label, xlabel="X (m)")
    axes[0].set_ylabel("Y (m)")
    fig.tight_layout()
    fig.savefig("figures/spatial-grid.png", dpi=210, bbox_inches="tight")
    plt.close(fig)


def compare_lines(ax, track, trajectory, planned, progress):
    """Show the driven line and signed lateral distances at full scale."""
    map_ax, offset_ax = ax
    draw_track(map_ax, track)
    s, points = track["s_dist"], track["waypts"]
    map_ax.plot(*points.T, "--", color="#647989", lw=1)
    map_ax.plot(*planned.T, color=ORANGE, lw=1)
    map_ax.plot(*trajectory.T, color=TEAL, lw=1)
    map_ax.axis("off")

    def signed_offset(positions, samples):
        centre = mk.interp_track(samples, s, points)
        tangent = mk.interp_track(samples + 0.01, s, points) - mk.interp_track(samples - 0.01, s, points)
        normal = np.column_stack((-tangent[:, 1], tangent[:, 0]))
        normal /= np.linalg.norm(normal, axis=1)[:, None]
        return ((positions - centre) * normal).sum(axis=1)

    offset_ax.axhline(0, ls="--", color="#647989", label="Official centreline")
    offset_ax.plot(s, signed_offset(planned, s), color=ORANGE, label="Planning line")
    offset_ax.plot(progress, signed_offset(trajectory, progress), color=TEAL, label="Kart trajectory")
    offset_ax.set(xlim=(0, s[-1]), ylim=(-4, 4), ylabel="Left offset (m)")
    offset_ax.grid(alpha=.2)


def main():
    Path("figures").mkdir(exist_ok=True)
    plt.rcParams.update({"font.size": 12, "text.color": INK, "axes.spines.top": False,
                         "axes.spines.right": False})
    fig, axes = plt.subplots(3, 2, figsize=(10, 9), width_ratios=(1, 2.2))
    bend_figures()
    lines, panels = plt.subplots(3, 2, figsize=(10, 9), width_ratios=(1, 2.2))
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
            if controller is time_optimal_controller:
                planned = controller._profile["path_points"]
                panels[circuit - 1, 0].set_title(f"Circuit {circuit}", weight="bold")
                positions = np.vstack((mk.initial_state(track)[:2], result["traj"][:-1]))
                compare_lines(panels[circuit - 1], track, positions, planned, samples[:, 0])
                if circuit == 3:
                    detail(track, result["traj"], planned)
    panels[-1, 1].set_xlabel("Distance along official centreline (m)")
    lines.legend(*panels[0, 1].get_legend_handles_labels(), loc="upper center", ncol=3, frameon=False)
    lines.tight_layout(rect=(0, 0, 1, 0.96))
    lines.savefig("figures/lines.png", dpi=210, bbox_inches="tight")
    plt.close(lines)
    axes[-1, 1].set_xlabel("Distance along official centreline (m)")
    fig.legend(*axes[0, 1].get_legend_handles_labels(), loc="upper center", ncol=3, frameon=False)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig("figures/results.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
