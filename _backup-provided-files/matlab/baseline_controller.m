function [delta, ax_cmd] = baseline_controller(state, s_progress, s_dist, waypts, P)
%BASELINE_CONTROLLER  Pure pursuit on the centreline plus a speed loop.
%
%   This is the reference your controller is compared against.  It aims at a
%   point P.look_ahead metres further along the centreline and holds a
%   constant target speed, so it makes no attempt to slow down for corners
%   and no attempt to find a racing line.
%
%   state      = [X; Y; psi; vx; vy; r]
%   s_progress = arc length of the kart's projection on the centreline
%   s_dist     = cumulative arc length of the centreline samples
%   waypts     = Nx2 centreline samples
%   P          = the struct returned by kart_params()

    x = state(1); y = state(2); psi = state(3); vx = state(4);

    p_target    = interp_track(s_progress + P.look_ahead, s_dist, waypts);
    dir_vec     = p_target - [x; y];
    heading_err = angle_wrap(atan2(dir_vec(2), dir_vec(1)) - psi);

    delta  = min(max(P.k_delta * heading_err, -P.max_steer), P.max_steer);
    ax_cmd = min(max(P.k_vx * (P.vx_ref - vx), P.max_brake), P.max_accel);
end
