function th_wrapped = angle_wrap(th)
%ANGLE_WRAP  Wrap an angle to [-pi, pi].
    th_wrapped = mod(th + pi, 2*pi) - pi;
end
