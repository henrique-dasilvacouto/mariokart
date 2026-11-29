function P = kart_params()
%KART_PARAMS  Vehicle, actuation and simulation constants.
%   These are fixed by the assignment -- do not change them.

    % vehicle
    P.m  = 150.0;      % kg
    P.Iz = 20.0;       % kg m^2
    P.lf = 0.7;        % m
    P.lr = 0.7;        % m
    P.Cf = 800.0;      % N/rad
    P.Cr = 800.0;      % N/rad

    % track and integration
    P.track_width = 4.0;        % m, half-width about the centreline
    P.dt          = 0.02;       % s

    % actuation limits
    P.max_steer = deg2rad(25.0);
    P.max_accel =  4.0;
    P.max_brake = -6.0;

    % controller defaults offered to your controller
    P.vx_ref     = 12.0;
    P.k_delta    = 2.0;
    P.k_vx       = 2.0;
    P.look_ahead = 6.0;
    P.a_lat_max  = 6.0;
    P.nsamples   = 20;
end
