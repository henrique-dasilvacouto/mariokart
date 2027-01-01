"""Draw the three circuits for the assignment handout.

The geometry itself lives in tracks.py, which is the single authoritative
source: this script only draws it, so the handout figure and the simulators
cannot disagree.

Run it from the project folder:

    PYTHONPATH=mariokart-henrique python -m experiments.make_track_figures --combined

It writes fig_tracks.pdf (the three circuits side by side) and
fig_track1-3.pdf (the individual panels) in figures/, and
regenerates track_data.m and tracks.csv for the Matlab simulator.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import tracks
from tracks import TRACK_WIDTH, NAMES, centerline, boundaries, geometry, self_intersects

OUT_DIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                        "..", "figures"))


# -------------------------------------------------------------- drawing
def _panel(ax, tx, ty, title, arrow=(18, 46), span=None):
    lx, ly, rx, ry = boundaries(tx, ty)
    ax.fill(np.concatenate([lx, rx[::-1]]), np.concatenate([ly, ry[::-1]]),
            color="0.90", lw=0, zorder=0)
    ax.plot(lx, ly, "k-", lw=2.6, zorder=2)
    ax.plot(rx, ry, "k-", lw=2.6, zorder=2)
    ax.plot(tx, ty, "--", color="0.55", lw=1.7, zorder=3)
    ax.plot([lx[0], rx[0]], [ly[0], ry[0]], color="0.35", lw=8, zorder=4,
            solid_capstyle="butt")
    i, j = arrow
    ax.annotate("", xy=(tx[j], ty[j]), xytext=(tx[i], ty[i]),
                arrowprops=dict(arrowstyle="-|>", color="0.15", lw=3.0,
                                mutation_scale=26), zorder=5)
    ax.set_aspect("equal")
    if span is not None:                 # same metres-per-inch in every panel
        cx, cy = 0.5 * (lx.min() + lx.max()), 0.5 * (ly.min() + ly.max())
        ax.set_xlim(cx - span / 2, cx + span / 2)
        ax.set_ylim(cy - span / 2, cy + span / 2)
    ax.set_title(title, pad=8)
    ax.set_xlabel("$X$ [m]")
    ax.grid(alpha=0.25)


def main(combined=False):
    """Write the three circuit panels the handout uses.

    With combined=True (the --combined flag) it also writes fig_tracks.pdf,
    the three circuits side by side in one figure.  The handout does not use
    that one, so it is off by default and the project folder stays clean.
    """
    circuits = {k: centerline(k) for k in (1, 2, 3)}

    span = 10.0 + max(max(t[0].max() - t[0].min(), t[1].max() - t[1].min())
                     for t in circuits.values())

    if combined:
        # drawn large and reduced to \linewidth, so the annotation must be
        # sized for that reduction, not for this canvas
        plt.rcParams.update({"font.size": 21})
        fig, axes = plt.subplots(1, 3, figsize=(13.2, 5.1))
        for ax, k in zip(axes, (1, 2, 3)):
            _panel(ax, *circuits[k], NAMES[k], span=span)
        axes[0].set_ylabel("$Y$ [m]")
        fig.tight_layout()
        fig.savefig(os.path.join(OUT_DIR, "fig_tracks.pdf"), bbox_inches="tight", dpi=200)
        plt.close(fig)

    # individual panels, drawn at the same scale as each other and placed
    # two-up in the handout, so they are annotated for a milder reduction
    plt.rcParams.update({"font.size": 15})
    for k in (1, 2, 3):
        f1, a1 = plt.subplots(figsize=(5.2, 5.0))
        _panel(a1, *circuits[k], NAMES[k], span=span)
        a1.set_ylabel("$Y$ [m]")
        f1.tight_layout()
        f1.savefig(os.path.join(OUT_DIR, f"fig_track{k}.pdf"), bbox_inches="tight", dpi=200)
        plt.close(f1)

    tracks.export(os.path.join(OUT_DIR, "track_data.m"), os.path.join(OUT_DIR, "tracks.csv"))

    for k in (1, 2, 3):
        tx, ty = circuits[k]
        L, radius = geometry(tx, ty)
        lx, ly, rx, ry = boundaries(tx, ty)
        bad = self_intersects(lx, ly) or self_intersects(rx, ry)
        print(f"{NAMES[k]:<10s} length {L:6.1f} m   min radius {radius.min():5.1f} m"
              f"   start ({tx[0]:7.2f}, {ty[0]:7.2f})"
              f"   boundaries cross: {bad}")
    extra = " and fig_tracks.pdf" if combined else ""
    print(f"wrote fig_track1-3.pdf{extra} to {OUT_DIR}")
    print("regenerated track_data.m and tracks.csv for the Matlab simulator")


if __name__ == "__main__":
    import sys
    main(combined="--combined" in sys.argv)
