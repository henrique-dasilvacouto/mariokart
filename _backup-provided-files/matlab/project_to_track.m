function [s_hat, p_hat] = project_to_track(p, s_dist, waypts)
%PROJECT_TO_TRACK  Closest point on the centreline polyline, and its arc length.
    p = double(p(:));
    P0 = waypts(1:end-1,:);
    P1 = waypts(2:end,:);
    V  = P1 - P0;
    vv = max(sum(V.^2,2), 1e-12);
    W  = [p(1) - P0(:,1), p(2) - P0(:,2)];
    alpha = min(max(sum(W.*V,2)./vv, 0.0), 1.0);
    proj  = P0 + [alpha, alpha].*V;
    d2 = (p(1)-proj(:,1)).^2 + (p(2)-proj(:,2)).^2;
    [~, k] = min(d2);
    p_hat = proj(k,:)';
    s_hat = mod(s_dist(k) + alpha(k)*sqrt(vv(k)), s_dist(end));
end
