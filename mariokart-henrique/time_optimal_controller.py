"""Speed planning and steering for the 4SC000 Mario Kart challenge."""

import numpy as np

from mariokart import (
    K_DELTA,
    K_VX,
    MAX_ACCEL,
    MAX_BRAKE,
    MAX_STEER,
    VX_REF,
    angle_wrap,
    curvature_at_s,
    interp_track,
    simulate,
    vmax_from_lateral_acc,
)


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
    k_vx: float = K_VX,
    speed_feedback=None,
    **_ignored: object,
) -> tuple[float, float]:
    """Return steering (rad) and longitudinal acceleration (m/s²).

    Steering and speed use independent preview distances in metres.
    The planned profile replaces the simulator's constant vx_ref.
    Planning uses a positive braking magnitude (a_dec), while max_brake
    is the negative lower bound on the acceleration command.
    Experiments can supply a speed feedback function in place of P control.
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
    error = target_speed - speed
    command = k_vx * error if speed_feedback is None else speed_feedback(error, speed)
    acceleration = np.clip(command, max_brake, max_accel)
    return float(steering), float(acceleration)


if __name__ == "__main__":
    total = 0.0
    for circuit in (1, 2, 3):
        lap = simulate(circuit, time_optimal_controller, animate=False, verbose=True)
        if not (lap["finished"] and lap["on_track"]):
            raise SystemExit(f"Invalid lap on circuit {circuit}")
        total += lap["lap_time"]
    print(f"Total: {total:.2f} s")
