function xdot = bicycle_dynamics(state, delta, ax_cmd, params)
%BICYCLE_DYNAMICS  Planar dynamic bicycle model with linear tyres.
%   state = [X; Y; psi; vx; vy; r]
    psi = state(3);
    vx  = state(4); vy = state(5); r = state(6);
    m  = params.m; Iz = params.Iz; lf = params.lf; lr = params.lr;
    Cf = params.Cf; Cr = params.Cr;

    vx_safe = max(vx, 0.5);
    alpha_f = delta - atan2(vy + lf*r, vx_safe);
    alpha_r =       - atan2(vy - lr*r, vx_safe);
    Fyf = Cf * alpha_f; Fyr = Cr * alpha_r;

    x_dot   = vx*cos(psi) - vy*sin(psi);
    y_dot   = vx*sin(psi) + vy*cos(psi);
    psi_dot = r;
    vx_dot = ax_cmd + (-Fyf*sin(delta))/m + r*vy;
    vy_dot = (Fyf*cos(delta) + Fyr)/m - r*vx;
    r_dot  = (lf*Fyf*cos(delta) - lr*Fyr)/Iz;

    xdot = [x_dot; y_dot; psi_dot; vx_dot; vy_dot; r_dot];
end
