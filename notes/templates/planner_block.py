# ============================================================
# Speed-profile planner (replaces the stub time_optimal_controller)
# ============================================================
# Tunable defaults. Final values are set after the DOE; see notes/.
A_LAT_MAX = 8.0      # lateral acceleration budget for corner speed [m/s^2]
A_DEC = 6.0          # braking deceleration used in the backward pass [m/s^2]
V_TOP = 20.0         # top speed ceiling [m/s]
SPEED_LOOK = 4.0     # look-ahead for the speed lookup [m]
PROFILE_DS = 0.5     # arc-length step of the speed profile [m]
LOOK_AHEAD_STEER = 4.0  # pure-pursuit look-ahead for steering [m]

_PROFILE_CACHE = {}


def build_speed_profile(s_dist, waypts, a_lat_max, v_top, a_acc, a_dec, ds):
    """Target speed v(s) on a grid of step ds over one lap.

    Uses only the centreline (s_dist, waypts), never the circuit identity.
    Forward pass: speed may grow at a_acc. Backward pass: speed may shrink
    at a_dec, so braking starts early enough for the next corner.
    The passes run over two laps and the second lap is kept, so the finish
    line is not treated as a boundary condition.
    """
    L = float(s_dist[-1])
    n = int(np.ceil(L / ds))
    s_grid = np.arange(n) * ds
    kappa = curvature_at_s(s_grid, s_dist, waypts, ds=1.0)
    v_lim = np.minimum(v_top, vmax_from_lateral_acc(kappa, a_lat_max))

    vl = np.concatenate([v_lim, v_lim])
    v = np.zeros_like(vl)
    for i in range(1, 2 * n):                      # forward: accelerate
        v[i] = min(vl[i], np.sqrt(v[i - 1] ** 2 + 2 * a_acc * ds))
    for i in range(2 * n - 2, -1, -1):             # backward: brake
        v[i] = min(v[i], np.sqrt(v[i + 1] ** 2 + 2 * a_dec * ds))
    return s_grid, v[n:2 * n]


def time_optimal_controller(state, s_progress, s_dist, waypts,
                            vx_ref=VX_REF, max_accel=MAX_ACCEL, max_brake=MAX_BRAKE,
                            look_ahead=LOOK_AHEAD_STEER, k_delta=K_DELTA,
                            max_steer=MAX_STEER, a_lat_max=A_LAT_MAX,
                            a_dec=A_DEC, v_top=V_TOP, speed_look=SPEED_LOOK,
                            ds=PROFILE_DS, **_ignored):
    """Pure-pursuit steering + curvature-based speed profile.

    Steering: aim at a point look_ahead metres along the centreline.
    Speed: look up the precomputed target speed at the current progress plus
    speed_look, then command a proportional acceleration, clipped to the limits.
    """
    x, y, psi, vx = state[0], state[1], state[2], state[3]

    # steering: pure pursuit
    p_target = interp_track(s_progress + look_ahead, s_dist, waypts)
    dir_vec = p_target - np.array([x, y])
    heading_err = angle_wrap(np.arctan2(dir_vec[1], dir_vec[0]) - psi)
    delta = float(np.clip(k_delta * heading_err, -max_steer, max_steer))

    # speed: cached profile, built once per centreline
    key = (len(s_dist), float(s_dist[-1]), float(waypts[0, 0]), float(waypts[0, 1]),
           a_lat_max, v_top, max_accel, a_dec, ds)
    if key not in _PROFILE_CACHE:
        _PROFILE_CACHE[key] = build_speed_profile(s_dist, waypts, a_lat_max, v_top,
                                                  max_accel, a_dec, ds)
    s_grid, v_grid = _PROFILE_CACHE[key]
    s_q = (s_progress + speed_look) % float(s_dist[-1])
    vx_target = float(np.interp(s_q, s_grid, v_grid))

    ax_cmd = float(np.clip(K_VX * (vx_target - vx), max_brake, max_accel))
    return delta, ax_cmd


