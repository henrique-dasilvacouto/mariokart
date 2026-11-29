function vmax = vmax_from_lateral_acc(kappa, a_lat_max)
%VMAX_FROM_LATERAL_ACC  Largest speed with v^2*|kappa| <= a_lat_max.
    kabs = abs(kappa);
    if kabs < 1e-12
        vmax = 1e6;
    else
        vmax = sqrt(max(a_lat_max / kabs, 0.0));
    end
end
