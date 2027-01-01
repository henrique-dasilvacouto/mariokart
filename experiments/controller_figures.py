"""Reproduce the controller diagrams with PYTHONPATH=mariokart-henrique python -m experiments.controller_figures."""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import mariokart as mk
from doe_utils import initial_controller
from time_optimal_controller import time_optimal_controller

TEAL, ORANGE, INK = "#087777", "#c84c1c", "#223747"
plt.rcParams.update({"font.size": 12, "text.color": INK, "axes.labelcolor": INK,
                     "axes.spines.top": False, "axes.spines.right": False})


def save(fig, name):
    fig.savefig(f"figures/{name}.png", dpi=210, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)


def circuits():
    """Show all three official tracks at the same scale."""
    fig, axes = plt.subplots(1, 3, figsize=(10, 2.8))
    for number, ax in enumerate(axes, 1):
        track = mk.load_track(number)
        x, y = track["tx"], track["ty"]
        left_x, left_y, right_x, right_y = mk.tracks.boundaries(x, y)
        ax.fill(np.r_[left_x, right_x[::-1]], np.r_[left_y, right_y[::-1]], color="#dcebee")
        for edge in ((left_x, left_y), (right_x, right_y)):
            ax.plot(*edge, color=INK, lw=1)
        ax.plot(x, y, "--", color=TEAL, lw=1)
        ax.plot([left_x[0], right_x[0]], [left_y[0], right_y[0]], color=ORANGE, lw=3)
        cx, cy = (x.min() + x.max()) / 2, (y.min() + y.max()) / 2
        ax.set(aspect="equal", xlim=(cx - 85, cx + 85), ylim=(cy - 64, cy + 64))
        ax.set_title(f"Circuit {number}", weight="bold")
        ax.axis("off")
    fig.tight_layout(pad=0)
    save(fig, "circuits")


def feedback():
    """Trace both baseline commands and the measured states they share."""
    fig, ax = plt.subplots(figsize=(11, 2.6))
    ax.set(xlim=(0, 11), ylim=(.6, 3))
    ax.axis("off")

    def arrow(start, end):
        ax.annotate("", end, start, arrowprops=dict(arrowstyle="->", color=INK, lw=1.5))

    for x, label, gain, limit, measured in [
        (2, "Target bearing", "2", "±25°", "Heading"),
        (9, "Target speed", "2 s⁻¹", "−6 to +4 m/s²", "Forward speed"),
    ]:
        direction = 1 if x == 2 else -1
        ax.text(x, 2.72, label + "  (+)", ha="center", weight="bold")
        arrow((x, 2.62), (x, 2.16))
        ax.text(x, 1.96, "Error  ×  " + gain, ha="center", va="center",
                bbox=dict(boxstyle="round,pad=.35", fc="#dfefef", ec=TEAL))
        arrow((x, 1.68), (x, 1.25))
        ax.text(x, 1, limit, ha="center", va="center", color=ORANGE,
                bbox=dict(boxstyle="round,pad=.35", fc="#fff3ea", ec=ORANGE))
        arrow((x + direction, 1), (5.5 - direction * .62, 1))
        ax.text(x + direction * 1.94, 1.15, "Steering" if x == 2 else "Acceleration",
                ha="center")
        branch = x + direction * 2.15
        arrow((5.5, 1.96), (x + direction * .86, 1.96))
        ax.text(branch, 2.14, measured + " (−)", ha="center", color=TEAL)
    ax.plot([5.5, 5.5], [1.25, 1.96], color=INK)
    ax.scatter(5.5, 1.96, color=INK, s=12)
    ax.text(5.5, 1, "Kart", ha="center", va="center", color="white",
            bbox=dict(boxstyle="round,pad=.55", fc=INK))
    save(fig, "feedback")


def workflow():
    """Show where infeasible trials leave the controller comparison."""
    fig, ax = plt.subplots(figsize=(11, 2.4))
    ax.set(xlim=(0, 11), ylim=(0, 2.4))
    ax.axis("off")
    for x, label in zip((1.2, 4, 6.9, 9.8), (
        "Choose factor\ncombinations", "Simulate each\ncircuit", "All three\nlaps valid?", "Rank by\ntotal time",
    )):
        ax.text(x, 1.8, label, ha="center", va="center", weight="bold",
                bbox=dict(boxstyle="round,pad=.5", fc="#dfefef", ec=TEAL))
    for start, end in [(2.25, 2.96), (5.06, 5.94), (7.85, 8.86)]:
        ax.annotate("", (end, 1.8), (start, 1.8), arrowprops=dict(arrowstyle="->", color=INK))
    ax.text(8.35, 1.93, "Yes", ha="center")
    ax.annotate("", (6.9, .52), (6.9, 1.27), arrowprops=dict(arrowstyle="->", color=ORANGE))
    ax.text(7.05, .83, "No", color=ORANGE)
    ax.text(6.9, .16, "Record failure and exclude from ranking", ha="center", color=ORANGE)
    save(fig, "doe-workflow")


def baseline(target):
    samples = []

    def record(state, s, grid, points, **kwargs):
        samples.append((s, *state[:3]))
        return mk.baseline_controller(state, s, grid, points, **kwargs)

    mk.simulate(2, record, vx_ref=target)
    return np.array(samples)


def steering(track, samples):
    # Rotate the actual lap sample so that the kart faces right.
    s, x, y, heading = samples[1262]
    c, u = np.cos(heading), np.sin(heading)
    rotation = np.array([[c, -u], [u, c]])

    def local(points):
        return (points - [x, y]) @ rotation

    def centre(offset):
        return local(mk.interp_track(s + offset, track["s_dist"], track["waypts"]))

    fig, ax = plt.subplots(figsize=(10, 4))
    left, right = [local(np.column_stack(track[key])) for key in ("left", "right")]
    ax.fill(*np.vstack([left, right[::-1]]).T, color="#eaf1f3")
    for edge in (left, right):
        ax.plot(*edge.T, color=INK, lw=1.6)
    ax.plot(*centre(np.linspace(-10, 15, 180)).T, "--", color="#647989", lw=1.6)
    ax.plot(*centre(np.linspace(0, 6, 70)).T, color=TEAL, lw=3)
    foot, target = centre(0), centre(6)
    ax.plot([0, foot[0]], [0, foot[1]], color=INK, lw=2)
    ax.scatter(*foot, color=TEAL, zorder=5)
    ax.annotate("", (8, 0), (0, 0), arrowprops=dict(arrowstyle="->", lw=2, color=INK))
    ax.plot([0, target[0]], [0, target[1]], color=ORANGE, lw=2)
    ax.scatter(*target, color=ORANGE, s=70, zorder=6)
    ax.scatter(0, 0, color=INK, s=85, zorder=6)
    angle = np.linspace(0, np.arctan2(target[1], target[0]))
    ax.plot(3.2*np.cos(angle), 3.2*np.sin(angle), color=ORANGE, lw=2)
    ax.annotate("6.69° heading error", (3.2, 0.21), (1.0, 1.65),
                arrowprops=dict(arrowstyle="-", color=ORANGE), color=ORANGE)
    ax.text(-1.35, 0.28, "Kart", weight="bold")
    ax.text(6.4, 0.55, "Target", color=ORANGE, weight="bold")
    ax.text(6.3, -0.55, "Heading")
    ax.text(-0.15, -0.92, "1.46 m offset", ha="right")
    ax.text(-3.7, -2.35, "Centreline")
    ax.annotate("6 m along the centreline", centre(3), (1.3, -2.85),
                arrowprops=dict(arrowstyle="-", color=TEAL), color=TEAL)
    ax.set(xlim=(-4.4, 9.7), ylim=(-3.5, 2.85), aspect="equal")
    ax.axis("off")
    save(fig, "baseline-steering")


def excursion(track, laps):
    fig, ax = plt.subplots(figsize=(9, 3.1))
    for target, samples, color in zip((12, 12.5), laps, (TEAL, ORANGE)):
        s = samples[:, 0]
        closest = mk.interp_track(s, track["s_dist"], track["waypts"])
        distance = np.linalg.norm(samples[:, 1:3] - closest, axis=1)
        ax.plot(s, distance, color=color, lw=2.3, label=f"{target} m/s target")
        i = distance.argmax()
        ax.scatter(s[i], distance[i], color=color, zorder=4)
        ax.text(s[i]+0.45, distance[i] + (0.13 if target > 12 else -0.55),
                f"{distance[i]:.4f} m", color=color, weight="bold")
    ax.axhline(4, color=INK, ls="--", label="4 m limit")
    ax.set(xlim=(257, 269), ylim=(0, 4.65), xlabel="Distance along circuit 2 (m)",
           ylabel="Centreline offset (m)")
    ax.legend(loc="lower center", ncol=3, fontsize=10)
    save(fig, "baseline-offset")


def profile(track):
    grid, points = track["s_dist"], track["waypts"]
    # This figure illustrates the initial centreline plan with the 20 m/s ceiling.
    initial_controller(mk.initial_state(track), 0, grid, points)
    plan = time_optimal_controller._profile
    s = plan["grid"]
    curvature = mk.curvature_at_s(s, grid, points)
    limit = np.minimum(20, mk.vmax_from_lateral_acc(curvature, 8))
    fig, ax = plt.subplots(figsize=(9, 3.1))
    ax.fill_between(s, plan["speeds"], limit, color="#e3eeee")
    ax.plot(s, limit, "--", color=ORANGE, lw=1.8, label="Local speed limit")
    ax.plot(s, plan["speeds"], color=TEAL, lw=2.5, label="Planned speed")
    ax.text(3, 10.3, "Acceleration", color=TEAL)
    ax.text(64, 10.3, "Braking", color=TEAL)
    ax.set(xlim=(0, 145), ylim=(0, 22), xlabel="Distance along circuit 2 (m)",
           ylabel="Speed (m/s)")
    ax.legend(loc="lower left", ncol=2, fontsize=10)
    save(fig, "speed-plan")


if __name__ == "__main__":
    circuits()
    feedback()
    workflow()
    circuit = mk.load_track(2)
    reference = baseline(12)
    steering(circuit, reference)
    excursion(circuit, (reference, baseline(12.5)))
    profile(circuit)
