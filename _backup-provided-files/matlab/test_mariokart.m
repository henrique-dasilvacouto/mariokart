%TEST_MARIOKART  Check that the simulator works, and show how to use it.
%
%   Run it with
%       test_mariokart
%
%   It does three things:
%     1. checks the geometry of the three circuits;
%     2. drives all three circuits with both supplied controllers and prints
%        the lap times;
%     3. draws the three trajectories.
%
%   Neither supplied controller is meant to be good -- the baseline does not
%   slow down for corners at all, and the time-optimal stub only caps its
%   speed by the curvature ahead.  Beating them is the assignment.

clear; clc;
P = kart_params();
ok = true;

%% 1. circuit geometry ---------------------------------------------------
fprintf('======================================================================\n');
fprintf('1. Circuit geometry\n');
fprintf('======================================================================\n');
fprintf('%-12s%10s%12s%12s%10s%10s\n', 'circuit', 'length', 'min radius', ...
        'half-width', 'spacing', 'closure');
for k = 1:3
    T = load_track(k);
    seg = sqrt(sum(diff(T.waypts).^2, 2));
    closure = norm(T.waypts(end,:) - T.waypts(1,:));
    rmin = inf;
    for i = 1:4:numel(T.s_dist)
        kk = curvature_at_s(T.s_dist(i), T.s_dist, T.waypts, 2.0);
        if kk > 1e-9, rmin = min(rmin, 1/kk); end
    end
    fprintf('%-12s%8.1f m%10.1f m%10.1f m%8.3f m%10.0e\n', ...
            T.name, T.length, rmin, P.track_width, mean(seg), closure);
    ok = ok && closure < 1e-9 && rmin > 1.5*P.track_width;
end
fprintf('\n   geometry checks pass: %d\n', ok);

%% 2. one lap of each circuit --------------------------------------------
fprintf('\n======================================================================\n');
fprintf('2. One lap of each circuit\n');
fprintf('======================================================================\n');
fprintf('%-12s%26s%26s\n', '', 'baseline', 'time_optimal (stub)');
fprintf('%-12s%11s%13s%2s%11s%13s\n', 'circuit', 'lap [s]', 'max exc [m]', '', ...
        'lap [s]', 'max exc [m]');
res   = cell(3,2);
ctls  = {'baseline', 'time_optimal'};
total = [0 0];
for k = 1:3
    row = sprintf('%-12s', sprintf('Circuit %d', k));
    for c = 1:2
        r = mariokart('track', k, 'controller', ctls{c}, ...
                      'animate', false, 'verbose', false);
        res{k,c}  = r;
        total(c)  = total(c) + r.lap_time;
        if r.finished && r.on_track, flag = '  '; else, flag = ' !'; end
        row = [row sprintf('%11.2f%13.2f%2s', r.lap_time, r.max_excursion, flag)]; %#ok<AGROW>
        ok  = ok && r.finished && r.on_track;
    end
    fprintf('%s\n', row);
end
fprintf('%-12s%11.2f%15s%11.2f\n', 'Total', total(1), '', total(2));
fprintf('\n   all laps completed and stayed on the track: %d\n', ok);

%% 3. a picture ----------------------------------------------------------
figure('Color', 'w', 'Position', [100 100 1300 460]);
for k = 1:3
    subplot(1,3,k); hold on; axis equal;
    T = load_track(k);
    fill([T.left(:,1); flipud(T.right(:,1))], ...
         [T.left(:,2); flipud(T.right(:,2))], [0.88 0.88 0.88], 'EdgeColor', 'none');
    plot(T.left(:,1),  T.left(:,2),  'k-', 'LineWidth', 1.4);
    plot(T.right(:,1), T.right(:,2), 'k-', 'LineWidth', 1.4);
    plot(T.tx, T.ty, '--', 'Color', [0.6 0.6 0.6], 'LineWidth', 0.9);
    h = gobjects(1,2);
    for c = 1:2
        h(c) = plot(res{k,c}.traj(:,1), res{k,c}.traj(:,2), 'LineWidth', 1.6);
    end
    legend(h, sprintf('baseline  %.2f s', res{k,1}.lap_time), ...
              sprintf('stub  %.2f s',     res{k,2}.lap_time), ...
           'Location', 'best', 'FontSize', 8);
    title(T.name); xlabel('X [m]');
    if k == 1, ylabel('Y [m]'); end
end

fprintf('\n');
if ok
    fprintf('all checks passed\n');
else
    fprintf('*** SOME CHECKS FAILED ***\n');
end
