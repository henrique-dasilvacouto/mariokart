"""Check that the simulator works, and show how to use it.

Run it with

    python test_mariokart.py

It does three things:

  1. checks the geometry of the three circuits (closed, uniformly sampled,
     edges that do not cross, minimum corner radius comfortably larger than
     the track half-width);
  2. drives all three circuits with both supplied controllers and prints the
     lap times;
  3. draws the three trajectories to trajectories.png.

Neither supplied controller is meant to be good -- the baseline does not slow
down for corners at all, and the time-optimal stub only caps its speed by the
curvature ahead.  Beating them is the assignment.
"""
import numpy as np

import tracks
import mariokart as mk
from mariokart import TRACK_WIDTH

CONTROLLERS = [("baseline", mk.baseline_controller),
               ("time_optimal (stub)", mk.time_optimal_controller)]


def check_geometry():
    print("=" * 74)
    print("1. Circuit geometry")
    print("=" * 74)
    print(f"{'circuit':<12s}{'length':>10s}{'min radius':>12s}{'half-width':>12s}"
          f"{'spacing':>10s}{'closure':>10s}{'edges ok':>10s}")
    ok = True
    for k in (1, 2, 3):
        tx, ty = tracks.centerline(k)
        L, radius = tracks.geometry(tx, ty)
        lx, ly, rx, ry = tracks.boundaries(tx, ty)
        seg = np.hypot(np.diff(tx), np.diff(ty))
        closed = np.hypot(tx[-1] - tx[0], ty[-1] - ty[0])
        edges_ok = not (tracks.self_intersects(lx, ly) or tracks.self_intersects(rx, ry))
        uniform = (seg.max() - seg.min()) / seg.mean() < 0.01
        print(f"{tracks.NAMES[k]:<12s}{L:8.1f} m{radius.min():10.1f} m"
              f"{TRACK_WIDTH:10.1f} m{seg.mean():8.3f} m"
              f"{closed:10.0e}{str(edges_ok):>10s}")
        ok &= edges_ok and uniform and closed < 1e-9 and radius.min() > 2 * TRACK_WIDTH
    print(f"\n   geometry checks pass: {ok}")
    return ok


def run_laps():
    print()
    print("=" * 74)
    print("2. One lap of each circuit")
    print("=" * 74)
    print(f"{'':<12s}" + "".join(f"{n:^26s}" for n, _ in CONTROLLERS))
    print(f"{'circuit':<12s}" + "".join(f"{'lap [s]':>11s}{'max exc [m]':>13s}{'':>2s}"
                                        for _ in CONTROLLERS))
    results, ok = {}, True
    totals = {n: 0.0 for n, _ in CONTROLLERS}
    for k in (1, 2, 3):
        row = f"{tracks.NAMES[k]:<12s}"
        for name, ctl in CONTROLLERS:
            r = mk.simulate(k, ctl, animate=False)
            results[(k, name)] = r
            totals[name] += r["lap_time"]
            flag = "" if r["on_track"] and r["finished"] else " !"
            row += f"{r['lap_time']:11.2f}{r['max_excursion']:13.2f}{flag:>2s}"
            ok &= r["finished"] and r["on_track"]
        print(row)
    print(f"{'Total':<12s}" + "".join(f"{totals[n]:11.2f}{'':>15s}" for n, _ in CONTROLLERS))
    worst = max(r["max_excursion"] for r in results.values())
    print(f"\n   all laps completed and stayed on the track: {ok}")
    print(f"   worst excursion {worst:.2f} m of the {TRACK_WIDTH:.1f} m half-width, "
          f"so the off-track penalty is zero everywhere")
    return results, ok


def draw(results, path="trajectories.png"):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.8))
    for ax, k in zip(axes, (1, 2, 3)):
        tx, ty = tracks.centerline(k)
        lx, ly, rx, ry = tracks.boundaries(tx, ty)
        ax.fill(np.concatenate([lx, rx[::-1]]), np.concatenate([ly, ry[::-1]]),
                color="0.88", lw=0)
        ax.plot(lx, ly, "k-", lw=1.4)
        ax.plot(rx, ry, "k-", lw=1.4)
        ax.plot(tx, ty, "--", color="0.6", lw=0.9)
        for name, _ in CONTROLLERS:
            tr = results[(k, name)]["traj"]
            ax.plot(tr[:, 0], tr[:, 1], lw=1.6,
                    label=f"{name}  {results[(k, name)]['lap_time']:.2f} s")
        ax.set_aspect("equal")
        ax.set_title(tracks.NAMES[k])
        ax.set_xlabel("$X$ [m]")
        ax.legend(fontsize=8, loc="center", framealpha=0.85)
    axes[0].set_ylabel("$Y$ [m]")
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    print(f"\n3. wrote {path}")


def main():
    geo_ok = check_geometry()
    results, lap_ok = run_laps()
    draw(results)
    print("\nall checks passed" if geo_ok and lap_ok else "\n*** SOME CHECKS FAILED ***")


if __name__ == "__main__":
    main()
