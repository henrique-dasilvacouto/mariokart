function [delta, ax_cmd] = time_optimal_controller(state, s_progress, s_dist, waypts, P)
%TIME_OPTIMAL_CONTROLLER  *** THIS IS THE FUNCTION YOU HAVE TO REPLACE. ***
%
%   As given, it steers exactly like the baseline, and in addition looks a
%   short distance ahead, finds the tightest curvature in that window, and
%   caps the target speed at the value that keeps the lateral acceleration
%   within P.a_lat_max.
%
%   The circuit being driven reaches you only through s_dist and waypts,
%   which describe the centreline of whichever circuit the simulator was
%   started on.  A single implementation therefore runs on all three
%   circuits, and you are not allowed to detect which one you are on.

    x = state(1); y = state(2); psi = state(3); vx = state(4);

    % --- steering: pure pursuit, as in the baseline
    p_target    = interp_track(s_progress + P.look_ahead, s_dist, waypts);
    dir_vec     = p_target - [x; y];
    heading_err = angle_wrap(atan2(dir_vec(2), dir_vec(1)) - psi);
    delta = min(max(P.k_delta * heading_err, -P.max_steer), P.max_steer);

    % --- speed: cap at the tightest curvature in the window ahead
    s_vals = linspace(s_progress, s_progress + max(P.look_ahead*2.0, 1.0), P.nsamples);
    ds     = max(1.0, P.look_ahead/10.0);
    vmax   = inf;
    for i = 1:numel(s_vals)
        kappa = curvature_at_s(s_vals(i), s_dist, waypts, ds);
        vmax  = min(vmax, vmax_from_lateral_acc(kappa, P.a_lat_max));
    end
    vx_target = min(P.vx_ref, vmax);

    ax_cmd = min(max(P.k_vx * (vx_target - vx), P.max_brake), P.max_accel);
end
