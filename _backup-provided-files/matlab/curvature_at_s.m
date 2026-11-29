function kappa = curvature_at_s(s, s_dist, waypts, ds)
%CURVATURE_AT_S  Unsigned curvature, by the three-point circle method.
    p1 = interp_track(s - ds, s_dist, waypts);
    p2 = interp_track(s,      s_dist, waypts);
    p3 = interp_track(s + ds, s_dist, waypts);
    a = norm(p2 - p1); b = norm(p3 - p2); c = norm(p3 - p1);
    v1 = p2 - p1; v2 = p3 - p1;
    area = 0.5 * abs(v1(1)*v2(2) - v1(2)*v2(1));
    denom = a*b*c;
    if denom < 1e-9
        kappa = 0.0;
    else
        kappa = 4.0 * area / denom;
    end
end
