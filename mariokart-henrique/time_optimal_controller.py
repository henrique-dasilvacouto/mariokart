"""Speed planning and steering for the 4SC000 Mario Kart challenge."""

import numpy as np

from mariokart import (
    MAX_ACCEL,
    MAX_BRAKE,
    MAX_STEER,
    TRACK_WIDTH,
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
    look_ahead: float = 2.5,
    k_delta: float = 5.0,
    max_steer: float = MAX_STEER,
    a_lat_max: float = 9.5,
    a_dec: float = 6.0,
    v_top: float = np.inf,
    speed_look: float = 7.5,
    ds: float = 0.5,
    k_vx: float = 4.0,
    offset_m: float = 1.3,
    bend_m: float | None = None,
    curvature_scale: float = 0.05,
    speed_feedback=None,
    grid_mode: str = "fixed",
    **_ignored: object,
) -> tuple[float, float]:
    """Return steering (rad) and longitudinal acceleration (m/s²).

    The selected policy steers 2.5 m ahead and reads the planned speed
    7.5 m ahead on a curvature-dependent offset path. Both distances
    refer to the planned line. The simulator scores the original track.
    The planned profile replaces the simulator's constant vx_ref.
    Planning uses a positive braking magnitude (a_dec), while max_brake
    is the negative lower bound on the acceleration command.
    Experiments can supply a speed feedback function in place of P control.
    """

    # 1. Build a closed planning line from the supplied centreline.
    def check_path(points):
        """Reject collapsed edges and intersections of non-neighbouring segments."""
        edges = np.diff(points, axis=0)
        lengths = np.linalg.norm(edges, axis=1)
        if not np.all(np.isfinite(lengths) & (lengths > 1e-9)):
            raise ValueError("invalid path segment")
        # Only test pairs whose bounding boxes overlap on both axes.
        low = np.minimum(points[:-1], points[1:])
        high = np.maximum(points[:-1], points[1:])
        overlap = low[:, 0, None] <= high[:, 0]
        overlap &= low[:, 1, None] <= high[:, 1]
        i, j = np.where(np.triu(overlap & overlap.T, 2))

        def straddles(u, v):
            dx, dy = edges[u]
            sides = (points[v:v + 2] - points[u]) @ np.array([-dy, dx])
            return sides[0] * sides[1] <= 0

        for a, b in zip(i, j):
            if a == 0 and b == len(edges) - 1:
                continue
            if straddles(a, b) and straddles(b, a):
                raise ValueError("self-intersecting path")
        return np.r_[0.0, np.cumsum(lengths)]

    def offset_path():
        """Blend local and broad signed curvature around a closed lap."""
        if offset_m == 0:
            return s_dist, waypts
        if abs(offset_m) > TRACK_WIDTH:
            raise ValueError("offset exceeds track width")
        # Exclude the repeated endpoint when wrapping the nearly uniform samples.
        points = waypts[:-1]
        edges = np.diff(waypts, axis=0)
        previous = np.roll(edges, 1, axis=0)
        tangent = previous + edges
        tangent_length = np.linalg.norm(tangent, axis=1)
        normal = np.column_stack((-tangent[:, 1], tangent[:, 0]))
        normal /= tangent_length[:, None]
        turn = angle_wrap(np.arctan2(edges[:, 1], edges[:, 0])
                          - np.arctan2(previous[:, 1], previous[:, 0]))
        curvature = 2 * turn / tangent_length

        def smooth(width):
            radius = int(np.ceil(3 * width * len(points) / s_dist[-1]))
            distance = np.arange(-radius, radius + 1) * s_dist[-1] / len(points)
            weights = np.exp(-0.5 * (distance / width) ** 2)
            return np.convolve(np.pad(curvature, radius, mode="wrap"),
                               weights / weights.sum(), mode="valid")

        # Positive amplitude aims inside a curvature peak and outside on its flanks.
        shift = offset_m * np.tanh((smooth(4) - smooth(12)) / 0.02)
        line = points + shift[:, None] * normal
        line = np.vstack((line, line[0]))
        return check_path(line), line

    def plan_speeds(grid, lengths):
        """Apply the same two passes to fixed or variable segment lengths."""
        curvature = curvature_at_s(grid, distances, points, ds=1.0)
        corner_limits = vmax_from_lateral_acc(curvature, a_lat_max)

        # Plan over two laps so the initial rest condition falls on the first.
        speeds = np.tile(np.minimum(v_top, corner_limits), 2)
        speeds[0] = 0.0

        # Forward: limit each speed to what the kart can reach in one step.
        steps = np.tile(lengths, 2)
        accel_step = 2 * max_accel * steps
        for i in range(1, len(speeds)):
            reachable = np.sqrt(speeds[i - 1] ** 2 + accel_step[i - 1])
            speeds[i] = min(speeds[i], reachable)

        # Backward: leave enough distance to brake for the next speed limit.
        brake_step = 2 * a_dec * steps
        for i in range(len(speeds) - 2, -1, -1):
            entry_limit = np.sqrt(speeds[i + 1] ** 2 + brake_step[i])
            speeds[i] = min(speeds[i], entry_limit)

        return speeds[len(grid):]

    # 2. Reuse the speed plan while the track and planning settings match.
    settings = (offset_m, a_lat_max, v_top, max_accel, a_dec, ds, grid_mode)
    profile = getattr(time_optimal_controller, "_profile", None)
    if (
        profile is None
        or profile["distances"] is not s_dist
        or profile["waypoints"] is not waypts
        or profile["settings"] != settings
    ):
        distances, points = offset_path()
        grid = np.arange(0.0, distances[-1], ds)
        speeds = plan_speeds(grid, np.full(len(grid), ds))
        if grid_mode != "fixed":
            # Experiment 11 keeps the point count and closes the lap exactly.
            length = distances[-1]
            if grid_mode == "uniform":
                grid = np.linspace(0, length, len(grid), endpoint=False)
            elif grid_mode == "adaptive":
                positions = np.append(grid, length)
                travel = 2 * np.diff(positions) / (speeds + np.roll(speeds, -1))
                times = np.r_[0.0, np.cumsum(travel)]
                grid = np.interp(np.linspace(0, times[-1], len(grid), endpoint=False),
                                 times, positions)
            else:
                raise ValueError(f"Unknown grid mode: {grid_mode}")
            speeds = plan_speeds(grid, np.diff(np.append(grid, length)))

        profile = {
            "distances": s_dist,
            "waypoints": waypts,
            "settings": settings,
            "path_distances": distances,
            "path_points": points,
            "grid": grid,
            "speeds": speeds,
        }
        time_optimal_controller._profile = profile

    # 3. Map official centreline progress to arc length on the planned line.
    distances = profile["path_distances"]
    points = profile["path_points"]
    progress = np.interp(s_progress, s_dist, distances) if offset_m else s_progress

    # Only the adaptive DOE trials vary steering preview with curvature.
    if bend_m is not None and bend_m != look_ahead:
        curvature = curvature_at_s(progress, distances, points)
        look_ahead = bend_m + (look_ahead - bend_m) / (1 + curvature / curvature_scale)

    x, y, heading, speed = state[:4]
    target_x, target_y = interp_track(progress + look_ahead, distances, points)
    target_heading = np.arctan2(target_y - y, target_x - x)
    heading_error = angle_wrap(target_heading - heading)
    steering = np.clip(k_delta * heading_error, -max_steer, max_steer)

    # 4. Track the speed reference with a separate preview distance.
    preview = (progress + speed_look) % distances[-1]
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
