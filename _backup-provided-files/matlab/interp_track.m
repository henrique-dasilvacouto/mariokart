function p = interp_track(sq, s_dist, waypts)
%INTERP_TRACK  Point on the centreline at arc length sq, wrapping around.
    track_length = s_dist(end);
    while sq < 0, sq = sq + track_length; end
    while sq > track_length, sq = sq - track_length; end
    idx = find(s_dist <= sq, 1, 'last');
    if isempty(idx), idx = 1; end
    if idx >= numel(s_dist), idx = numel(s_dist)-1; end
    s0 = s_dist(idx); s1 = s_dist(idx+1);
    p0 = waypts(idx,:)'; p1 = waypts(idx+1,:)';
    if s1 > s0
        alpha = (sq - s0) / (s1 - s0);
    else
        alpha = 0.0;
    end
    p = (1-alpha)*p0 + alpha*p1;
end
