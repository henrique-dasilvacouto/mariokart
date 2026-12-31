"""Mario Kart challenge -- simulator for 4SC000, 2026-2027.

Three circuits are available; which one is driven is chosen with the
`track_id` argument (1, 2 or 3).  The geometry itself lives in tracks.py.

The goal is to complete one lap in minimum time without leaving the track
and without exceeding the input limits.

Typical use:

    python mariokart.py                      # circuit 1, animated
    python mariokart.py --track 2            # circuit 2
    python mariokart.py --track 3 --controller baseline
    python mariokart.py --track 2 --no-animate

or from your own code:

    from mariokart import simulate, baseline_controller
    out = simulate(track_id=2, controller=baseline_controller, animate=False)
    print(out["lap_time"])

You only have to modify `time_optimal_controller` at the bottom of this file.
"""
import argparse
import numpy as np

import tracks
from tracks import TRACK_WIDTH

# ============================================================
# Vehicle, actuation and simulation parameters (do not change)
# ============================================================
PARAMS = {"m": 150.0, "Iz": 20.0, "lf": 0.7, "lr": 0.7, "Cf": 800.0, "Cr": 800.0}

DT = 0.02                       # integration step [s]
MAX_STEER = np.deg2rad(25.0)    # steering limit [rad]
MAX_ACCEL = 4.0                 # longitudinal acceleration limit [m/s^2]
MAX_BRAKE = -6.0                # braking limit [m/s^2]

VX_REF = 12.0                   # reference speed offered to the controller
K_DELTA = 2.0                   # pure-pursuit steering gain
K_VX = 2.0                      # speed-loop gain
LOOK_AHEAD = 6.0                # pure-pursuit look-ahead distance [m]
A_LAT_MAX = 6.0                 # lateral acceleration budget [m/s^2]
NSAMPLES = 20                   # curvature samples ahead


# ============================================================
# Helper math functions
# ============================================================
def angle_wrap(th):
    """Wrap an angle to [-pi, pi]."""
    return (th + np.pi) % (2 * np.pi) - np.pi


def interp_track(sq, s_dist, waypts):
    """Point on the centreline at arc length sq, wrapping around the lap.

    Accepts a scalar or an array of arc lengths and returns a (2,) point or
    an (n, 2) array of points accordingly.
    """
    scalar = np.isscalar(sq) or np.ndim(sq) == 0
    sq = np.atleast_1d(np.asarray(sq, float)) % s_dist[-1]
    i = np.clip(np.searchsorted(s_dist, sq, side="right") - 1, 0, len(s_dist) - 2)
    s0, s1 = s_dist[i], s_dist[i + 1]
    a = np.where(s1 > s0, (sq - s0) / np.where(s1 > s0, s1 - s0, 1.0), 0.0)
    p = (1 - a)[:, None] * waypts[i] + a[:, None] * waypts[i + 1]
    return p[0] if scalar else p


def project_to_track(p, s_dist, waypts):
    """Closest point on the centreline polyline, and its arc length."""
    p = np.asarray(p, float)
    P0, P1 = waypts[:-1], waypts[1:]
    V = P1 - P0
    vv = np.maximum((V * V).sum(1), 1e-12)
    a = np.clip(((p - P0) * V).sum(1) / vv, 0.0, 1.0)
    proj = P0 + a[:, None] * V
    k = int(np.argmin(((p - proj) ** 2).sum(1)))
    return (s_dist[k] + a[k] * np.sqrt(vv[k])) % s_dist[-1], proj[k]


def curvature_at_s(s, s_dist, waypts, ds=1.0):
    """Unsigned curvature at arc length s, by the three-point circle method.

    Accepts a scalar or an array of arc lengths.
    """
    scalar = np.isscalar(s) or np.ndim(s) == 0
    s = np.atleast_1d(np.asarray(s, float))
    p1 = interp_track(s - ds, s_dist, waypts)
    p2 = interp_track(s, s_dist, waypts)
    p3 = interp_track(s + ds, s_dist, waypts)
    u, v = p2 - p1, p3 - p1
    a = np.hypot(*(p2 - p1).T)
    b = np.hypot(*(p3 - p2).T)
    c = np.hypot(*(p3 - p1).T)
    area = 0.5 * np.abs(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0])
    den = a * b * c
    kappa = np.where(den < 1e-9, 0.0, 4.0 * area / np.maximum(den, 1e-9))
    return float(kappa[0]) if scalar else kappa


def vmax_from_lateral_acc(kappa, a_lat_max):
    """Largest speed satisfying v^2 * |kappa| <= a_lat_max."""
    kabs = np.abs(kappa)
    return np.where(kabs < 1e-12, 1e6, np.sqrt(np.maximum(a_lat_max / np.maximum(kabs, 1e-12), 0.0)))


# ============================================================
# Vehicle dynamics (planar dynamic bicycle model)
# ============================================================
def bicycle_dynamics(state, delta, ax_cmd, params=PARAMS):
    """state = [X, Y, psi, vx, vy, r];  returns the state derivative."""
    x, y, psi, vx, vy, r = state
    m, Iz = params["m"], params["Iz"]
    lf, lr = params["lf"], params["lr"]
    Cf, Cr = params["Cf"], params["Cr"]

    vx_safe = vx if vx >= 0.5 else 0.5
    alpha_f = delta - np.arctan2(vy + lf * r, vx_safe)
    alpha_r = -np.arctan2(vy - lr * r, vx_safe)
    Fyf, Fyr = Cf * alpha_f, Cr * alpha_r

    return np.array([
        vx * np.cos(psi) - vy * np.sin(psi),
        vx * np.sin(psi) + vy * np.cos(psi),
        r,
        ax_cmd + (-Fyf * np.sin(delta)) / m + r * vy,
        (Fyf * np.cos(delta) + Fyr) / m - r * vx,
        (lf * Fyf * np.cos(delta) - lr * Fyr) / Iz,
    ])


# ============================================================
# Controllers
# ============================================================
def baseline_controller(state, s_progress, s_dist, waypts,
                        vx_ref=VX_REF, max_accel=MAX_ACCEL, max_brake=MAX_BRAKE,
                        look_ahead=LOOK_AHEAD, k_delta=K_DELTA,
                        max_steer=MAX_STEER, **_ignored):
    """Pure pursuit on the centreline plus a proportional speed loop.

    This is the reference against which your controller is compared.  It aims
    at a point `look_ahead` metres further along the centreline and holds a
    constant target speed, so it makes no attempt to slow down for corners and
    no attempt to find a racing line.
    """
    x, y, psi, vx = state[0], state[1], state[2], state[3]

    p_target = interp_track(s_progress + look_ahead, s_dist, waypts)
    dir_vec = p_target - np.array([x, y])
    heading_err = angle_wrap(np.arctan2(dir_vec[1], dir_vec[0]) - psi)
    delta = float(np.clip(k_delta * heading_err, -max_steer, max_steer))

    ax_cmd = float(np.clip(K_VX * (vx_ref - vx), max_brake, max_accel))
    return delta, ax_cmd


def time_optimal_controller(
    state: np.ndarray,
    s_progress: float,
    s_dist: np.ndarray,
    waypts: np.ndarray,
    vx_ref: float = VX_REF,
    max_accel: float = MAX_ACCEL,
    max_brake: float = MAX_BRAKE,
    look_ahead: float = 4.0,
    k_delta: float = K_DELTA,
    max_steer: float = MAX_STEER,
    a_lat_max: float = 8.0,
    a_dec: float = 6.0,
    v_top: float = 20.0,
    speed_look: float = 4.0,
    ds: float = 0.5,
    **_ignored: object,
) -> tuple[float, float]:
    """Return steering (rad) and longitudinal acceleration (m/s²).

    Steering and speed use independent preview distances in metres.
    The planned profile replaces the simulator's constant vx_ref.
    Planning uses a positive braking magnitude (a_dec), while max_brake
    is the negative lower bound on the acceleration command.
    """
    x, y, heading, speed = state[:4]
    target_x, target_y = interp_track(s_progress + look_ahead, s_dist, waypts)
    target_heading = np.arctan2(target_y - y, target_x - x)
    heading_error = angle_wrap(target_heading - heading)
    steering = np.clip(k_delta * heading_error, -max_steer, max_steer)

    # The simulator reuses the same centreline arrays throughout a lap.
    settings = (a_lat_max, v_top, max_accel, a_dec, ds)
    profile = getattr(time_optimal_controller, "_profile", None)
    if (
        profile is None
        or profile["distances"] is not s_dist
        or profile["waypoints"] is not waypts
        or profile["settings"] != settings
    ):
        grid = np.arange(0.0, s_dist[-1], ds)
        curvature = curvature_at_s(grid, s_dist, waypts, ds=1.0)
        corner_limits = vmax_from_lateral_acc(curvature, a_lat_max)

        # Plan over two laps so the initial rest condition falls on the first.
        speeds = np.tile(np.minimum(v_top, corner_limits), 2)
        speeds[0] = 0.0

        # Forward: limit each speed to what the kart can reach in one step.
        accel_step = 2 * max_accel * ds
        for i in range(1, len(speeds)):
            reachable = np.sqrt(speeds[i - 1] ** 2 + accel_step)
            speeds[i] = min(speeds[i], reachable)

        # Backward: leave enough distance to brake for the next speed limit.
        brake_step = 2 * a_dec * ds
        for i in range(len(speeds) - 2, -1, -1):
            entry_limit = np.sqrt(speeds[i + 1] ** 2 + brake_step)
            speeds[i] = min(speeds[i], entry_limit)

        profile = {
            "distances": s_dist,
            "waypoints": waypts,
            "settings": settings,
            "grid": grid,
            "speeds": speeds[len(grid) :],
        }
        time_optimal_controller._profile = profile

    preview = (s_progress + speed_look) % s_dist[-1]
    target_speed = np.interp(preview, profile["grid"], profile["speeds"])
    acceleration = np.clip(K_VX * (target_speed - speed), max_brake, max_accel)
    return float(steering), float(acceleration)


CONTROLLERS = {"baseline": baseline_controller, "time_optimal": time_optimal_controller}


# ============================================================
# Simulation
# ============================================================
def load_track(track_id):
    """Everything the simulator needs about one circuit."""
    tx, ty = tracks.centerline(track_id)
    waypts = np.column_stack([tx, ty])
    s_dist = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(tx), np.diff(ty)))])
    lx, ly, rx, ry = tracks.boundaries(tx, ty)
    return {"id": track_id, "name": tracks.NAMES[track_id],
            "tx": tx, "ty": ty, "waypts": waypts, "s_dist": s_dist,
            "length": float(s_dist[-1]), "normals": tracks.normals(tx, ty),
            "left": (lx, ly), "right": (rx, ry)}


def initial_state(track):
    tx, ty = track["tx"], track["ty"]
    dx, dy = np.gradient(tx), np.gradient(ty)
    return np.array([tx[0], ty[0], np.arctan2(dy[0], dx[0]), 0.1, 0.0, 0.0])


def simulate(track_id=1, controller=time_optimal_controller,
             vx_ref=VX_REF, animate=False, max_laps_time=None, verbose=False):
    """Drive one lap of circuit `track_id` and return what happened.

    Returns a dict with lap_time, penalty_offtrack, max_excursion, finished
    and the trajectory.  The lap only counts if the kart stayed inside the
    track, that is if max_excursion does not exceed the half-width.
    """
    if isinstance(controller, str):
        controller = CONTROLLERS[controller]
    track = load_track(track_id)
    s_dist, waypts = track["s_dist"], track["waypts"]
    L = track["length"]

    state = initial_state(track)
    s_progress, last_s = 0.0, 0.0
    t, penalty_offtrack, max_excursion = 0.0, 0.0, 0.0
    finished = False
    traj = []

    Tend = max_laps_time if max_laps_time is not None else L / max(vx_ref, 0.1) * 3.0

    anim = _Animation(track) if animate else None

    while t < Tend:
        delta, ax_cmd = controller(state, s_progress, s_dist, waypts, vx_ref=vx_ref)

        state = state + bicycle_dynamics(state, delta, ax_cmd) * DT

        s_progress, closest = project_to_track(state[:2], s_dist, waypts)
        dist_center = float(np.linalg.norm(state[:2] - closest))
        max_excursion = max(max_excursion, dist_center)

        if dist_center > TRACK_WIDTH:
            penalty_offtrack += (dist_center - TRACK_WIDTH) * DT

        traj.append(state[:2].copy())

        if last_s > L * 0.9 and s_progress < L * 0.1 and t > 1.0:
            finished = True
            break
        last_s = s_progress

        if anim is not None:
            anim.update(state, t, dist_center > TRACK_WIDTH)
        t += DT

    if anim is not None:
        anim.finish()

    out = {"track_id": track_id, "track_name": track["name"],
           "finished": finished, "lap_time": t,
           "penalty_offtrack": penalty_offtrack,
           "max_excursion": max_excursion,
           "on_track": max_excursion <= TRACK_WIDTH,
           "traj": np.array(traj), "length": L}
    if verbose:
        print(_format_result(out))
    return out


def _format_result(r):
    tag = "finished" if r["finished"] else "DID NOT FINISH"
    s = (f"{r['track_name']}: {tag}, lap {r['lap_time']:.2f} s, "
         f"max excursion {r['max_excursion']:.2f} m of {TRACK_WIDTH:.1f} m")
    if not r["on_track"]:
        s += "  -- LEFT THE TRACK, this lap does not count"
    return s


# ============================================================
# Animation (only used when animate=True)
# ============================================================
class _Animation:
    def __init__(self, track):
        import matplotlib.pyplot as plt
        from matplotlib.patches import Polygon
        self.plt = plt
        lx, ly = track["left"]
        rx, ry = track["right"]

        plt.ion()
        self.fig, ax = plt.subplots()
        self.fig.set_facecolor("white")
        ax.set_aspect("equal", adjustable="box")
        ax.add_patch(Polygon(np.column_stack([np.concatenate([lx, rx[::-1]]),
                                              np.concatenate([ly, ry[::-1]])]),
                             closed=True, facecolor=(0.2, 0.2, 0.2),
                             edgecolor="none", alpha=0.95))
        ax.plot(track["tx"], track["ty"], "w--", linewidth=1.0)

        n0, p0 = track["normals"][0], track["waypts"][0]
        ax.plot([p0[0] - n0[0] * TRACK_WIDTH, p0[0] + n0[0] * TRACK_WIDTH],
                [p0[1] - n0[1] * TRACK_WIDTH, p0[1] + n0[1] * TRACK_WIDTH],
                color="y", linewidth=3)
        ax.plot(lx, ly, "k", linewidth=2)
        ax.plot(rx, ry, "k", linewidth=2)

        self.traj_line, = ax.plot([], [], "c", linewidth=2)
        self.tx_hist, self.ty_hist = [], []

        k = 1.1
        self.body_local = np.array([[1.6, 0.0], [-1.0, 0.7], [-1.0, -0.7]]) * k
        self.canopy_local = np.array([[0.45, 0.18], [-0.05, 0.45], [-0.35, 0.05]]) * k
        self.wheel_local = np.array([[0.9, -0.6], [-0.9, -0.6], [0.9, 0.6], [-0.9, 0.6]]) * k
        self.body = Polygon(self.body_local, closed=True, facecolor=(0.9, 0.12, 0.12),
                            edgecolor="k", linewidth=1.4, zorder=10)
        self.canopy = Polygon(self.canopy_local, closed=True, facecolor=(0.2, 0.6, 1.0),
                              edgecolor="k", linewidth=0.9, zorder=12)
        ax.add_patch(self.body)
        ax.add_patch(self.canopy)
        self.wheels = []
        for _ in range(4):
            c = plt.Circle((0, 0), 0.28 * k, facecolor="black", edgecolor="k",
                           linewidth=0.6, zorder=9)
            ax.add_patch(c)
            self.wheels.append(c)

        m = 10
        ax.set_xlim(min(lx.min(), rx.min()) - m, max(lx.max(), rx.max()) + m)
        ax.set_ylim(min(ly.min(), ry.min()) - m, max(ly.max(), ry.max()) + m)
        self.txt = ax.text(0.02, 0.98, "", transform=ax.transAxes, va="top",
                           fontsize=11, fontweight="bold",
                           bbox=dict(facecolor=(1, 1, 1, 0.7), edgecolor="k"))
        ax.set_title(track["name"])
        ax.set_xlabel("$X$ [m]")
        ax.set_ylabel("$Y$ [m]")

    def update(self, state, t, off):
        c, s = np.cos(state[2]), np.sin(state[2])
        R = np.array([[c, -s], [s, c]])
        self.body.set_xy((R @ self.body_local.T).T + state[:2])
        self.canopy.set_xy((R @ self.canopy_local.T).T + state[:2])
        for w, o in zip(self.wheels, self.wheel_local):
            w.center = tuple((R @ o) + state[:2])
        self.body.set_facecolor((1, 1, 0) if off else (0.9, 0.12, 0.12))
        self.tx_hist.append(state[0])
        self.ty_hist.append(state[1])
        self.traj_line.set_data(self.tx_hist, self.ty_hist)
        self.txt.set_text(f"Time: {t:5.2f} s\nSpeed: {state[3]:5.2f} m/s")
        self.plt.pause(0.001)

    def finish(self):
        self.plt.ioff()
        self.plt.show()


# ============================================================
# Command line
# ============================================================
def main():
    ap = argparse.ArgumentParser(description="Mario Kart challenge simulator")
    ap.add_argument("--track", type=int, default=1, choices=(1, 2, 3),
                    help="which circuit to drive (default: 1)")
    ap.add_argument("--controller", default="time_optimal",
                    choices=sorted(CONTROLLERS), help="which controller to use")
    ap.add_argument("--no-animate", action="store_true", help="run without the figure")
    args = ap.parse_args()

    simulate(track_id=args.track, controller=CONTROLLERS[args.controller],
             animate=not args.no_animate, verbose=True)


if __name__ == "__main__":
    main()
