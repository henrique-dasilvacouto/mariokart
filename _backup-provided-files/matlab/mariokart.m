function out = mariokart(varargin)
%MARIOKART  Simulator for the Mario Kart challenge, 4SC000, 2026-2027.
%
%   Three circuits are available; which one is driven is chosen with the
%   'track' option.  The geometry lives in track_data.m.
%
%   The goal is to complete one lap in minimum time without leaving the
%   track and without exceeding the input limits.
%
%   Options (name/value pairs, all optional):
%     'track'       1, 2 or 3                        (default 1)
%     'controller'  'time_optimal' | 'baseline' | a function handle
%                                                    (default 'time_optimal')
%     'animate'     true or false                    (default true)
%     'vx_ref'      reference speed offered to the controller (default 12)
%     'verbose'     print the one-line summary                (default true)
%
%   Examples:
%     mariokart                                      % circuit 1, animated
%     mariokart('track', 2)
%     out = mariokart('track', 3, 'animate', false);
%     fprintf('%.2f s\n', out.lap_time);
%
%   You only have to modify time_optimal_controller.m.
%
%   See also BASELINE_CONTROLLER, TIME_OPTIMAL_CONTROLLER.

    % ---------------- options ----------------
    opt = struct('track', 1, 'controller', 'time_optimal', ...
                 'animate', true, 'vx_ref', [], 'verbose', true);
    if mod(numel(varargin), 2) ~= 0
        error('mariokart:options', 'Options must be given as name/value pairs.');
    end
    for i = 1:2:numel(varargin)
        name = lower(varargin{i});
        if ~isfield(opt, name)
            error('mariokart:options', 'Unknown option "%s".', varargin{i});
        end
        opt.(name) = varargin{i+1};
    end

    P = kart_params();
    if ~isempty(opt.vx_ref), P.vx_ref = opt.vx_ref; end

    if ischar(opt.controller) || isstring(opt.controller)
        switch lower(char(opt.controller))
            case 'baseline',     ctl = @baseline_controller;
            case 'time_optimal', ctl = @time_optimal_controller;
            otherwise, error('mariokart:controller', ...
                             'Unknown controller "%s".', char(opt.controller));
        end
    else
        ctl = opt.controller;
    end

    T = load_track(opt.track);
    s_dist = T.s_dist;  waypts = T.waypts;  L = T.length;

    % ---------------- initial state ----------------
    state = [T.tx(1); T.ty(1); T.psi0; 0.1; 0.0; 0.0];

    Tend   = L / max(P.vx_ref, 0.1) * 3.0;
    nsteps = ceil(Tend / P.dt) + 2;

    s_progress = 0.0;  last_s = 0.0;  t = 0.0;
    penalty_offtrack = 0.0;  max_excursion = 0.0;
    finished = false;
    traj = zeros(nsteps, 2);  nt = 0;

    if opt.animate
        A = start_animation(T, P);
    end

    % ---------------- main loop ----------------
    while t < Tend
        [delta, ax_cmd] = ctl(state, s_progress, s_dist, waypts, P);

        state = state + bicycle_dynamics(state, delta, ax_cmd, P) * P.dt;

        [s_progress, closest] = project_to_track(state(1:2), s_dist, waypts);
        dist_center = norm(state(1:2) - closest);
        max_excursion = max(max_excursion, dist_center);

        if dist_center > P.track_width
            penalty_offtrack = penalty_offtrack + (dist_center - P.track_width)*P.dt;
        end

        nt = nt + 1;  traj(nt,:) = state(1:2)';

        if last_s > L*0.9 && s_progress < L*0.1 && t > 1.0
            finished = true;
            break;
        end
        last_s = s_progress;

        if opt.animate
            A = update_animation(A, state, t, dist_center > P.track_width);
        end
        t = t + P.dt;
    end

    % ---------------- result ----------------
    out.track_id         = opt.track;
    out.track_name       = T.name;
    out.finished         = finished;
    out.lap_time         = t;
    out.penalty_offtrack = penalty_offtrack;
    out.max_excursion    = max_excursion;
    out.on_track         = max_excursion <= P.track_width;
    out.traj             = traj(1:nt,:);
    out.length           = L;

    if opt.verbose
        if finished, tag = 'finished'; else, tag = 'DID NOT FINISH'; end
        fprintf('%s: %s, lap %.2f s, max excursion %.2f m of %.1f m', ...
                T.name, tag, out.lap_time, out.max_excursion, P.track_width);
        if ~out.on_track
            fprintf('  -- LEFT THE TRACK, this lap does not count');
        end
        fprintf('\n');
    end
end

% ===================== animation =====================
function A = start_animation(T, P)
    figure('Color','w'); clf; A.ax = gca; axis equal; hold on;
    patch('XData', [T.left(:,1); flipud(T.right(:,1))], ...
          'YData', [T.left(:,2); flipud(T.right(:,2))], ...
          'FaceColor', [0.2 0.2 0.2], 'EdgeColor', 'none', 'FaceAlpha', 0.95);
    plot(T.tx, T.ty, 'w--', 'LineWidth', 1.0);
    n0 = T.normal(1,:);  p0 = T.waypts(1,:);
    plot([p0(1)-n0(1)*P.track_width, p0(1)+n0(1)*P.track_width], ...
         [p0(2)-n0(2)*P.track_width, p0(2)+n0(2)*P.track_width], 'y-', 'LineWidth', 3);
    plot(T.left(:,1),  T.left(:,2),  'k', 'LineWidth', 2);
    plot(T.right(:,1), T.right(:,2), 'k', 'LineWidth', 2);

    A.traj_line = plot(nan, nan, 'c-', 'LineWidth', 2);
    A.tx = []; A.ty = [];

    k = 1.1;
    A.body_local   = [1.6 0.0; -1.0 0.7; -1.0 -0.7] * k;
    A.canopy_local = [0.45 0.18; -0.05 0.45; -0.35 0.05] * k;
    A.wheel_local  = [0.9 -0.6; -0.9 -0.6; 0.9 0.6; -0.9 0.6] * k;
    A.wheel_r      = 0.28 * k;
    A.body   = patch('XData', A.body_local(:,1),   'YData', A.body_local(:,2), ...
                     'FaceColor', [0.9 0.12 0.12], 'EdgeColor', 'k', 'LineWidth', 1.4);
    A.canopy = patch('XData', A.canopy_local(:,1), 'YData', A.canopy_local(:,2), ...
                     'FaceColor', [0.2 0.6 1.0],  'EdgeColor', 'k', 'LineWidth', 0.9);
    A.wheels = gobjects(1,4);
    for i = 1:4
        A.wheels(i) = rectangle('Position', [0 0 2*A.wheel_r 2*A.wheel_r], ...
            'Curvature', [1 1], 'FaceColor', 'k', 'EdgeColor', 'k', 'LineWidth', 0.6);
    end

    m = 10;
    xlim([min(T.right(:,1))-m, max(T.left(:,1))+m]);
    ylim([min(T.right(:,2))-m, max(T.left(:,2))+m]);
    A.txt = text(0.02, 0.98, '', 'Units', 'normalized', ...
        'VerticalAlignment', 'top', 'FontSize', 11, 'FontWeight', 'bold', ...
        'BackgroundColor', [1 1 1], 'EdgeColor', 'k');
    title(T.name); xlabel('X [m]'); ylabel('Y [m]');
    drawnow;
end

function A = update_animation(A, state, t, off)
    c = cos(state(3)); s = sin(state(3));
    R = [c -s; s c];
    bw = (R * A.body_local')'   + state(1:2)';
    cw = (R * A.canopy_local')' + state(1:2)';
    set(A.body,   'XData', bw(:,1), 'YData', bw(:,2));
    set(A.canopy, 'XData', cw(:,1), 'YData', cw(:,2));
    for i = 1:4
        wp = (R * A.wheel_local(i,:)')' + state(1:2)';
        set(A.wheels(i), 'Position', ...
            [wp(1)-A.wheel_r, wp(2)-A.wheel_r, 2*A.wheel_r, 2*A.wheel_r]);
    end
    if off
        set(A.body, 'FaceColor', [1 1 0]);
    else
        set(A.body, 'FaceColor', [0.9 0.12 0.12]);
    end
    A.tx(end+1) = state(1);  A.ty(end+1) = state(2);
    set(A.traj_line, 'XData', A.tx, 'YData', A.ty);
    set(A.txt, 'String', sprintf('Time: %5.2f s\nSpeed: %5.2f m/s', t, state(4)));
    drawnow limitrate;
    pause(0.005)
end
