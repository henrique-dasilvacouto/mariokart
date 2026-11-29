"""The three circuits of the 2026-2027 Mario Kart challenge.

This module is the single authoritative source of the track geometry.  The
simulator, the handout figure and the Matlab data file are all generated from
it, so they cannot disagree.

Circuit 1 is the circuit used in 2025-2026, rebuilt from the control points in
Project1_MarioKart_starter.m so that it is bit-for-bit the same centreline.

Circuits 2 and 3 are new.  They are specified as a cyclic list of straights
and circular arcs.  An arc turns the heading by a given angle at a given
radius; a straight does not turn at all.  If the turn angles sum to +/- 360
degrees the heading comes back to where it started, and all that remains is to
choose the straight lengths so that the *position* closes too -- two linear
equations (dx = 0, dy = 0) in as many unknowns as there are straights, solved
below by least squares with the lengths kept positive.  Specifying a circuit
this way instead of splining through waypoints means the minimum corner radius
is an input, not something discovered afterwards.

Run this file directly to print a summary of all three circuits and to
regenerate track_data.m and tracks.csv for the Matlab simulator.
"""
import numpy as np

TRACK_WIDTH = 4.0        # metres, half-width of the track about the centreline
N_SAMPLES = 500          # centreline samples, as in the 2025-2026 code
_DS = 0.25               # step used while walking a circuit, metres

NAMES = {1: "Circuit 1", 2: "Circuit 2", 3: "Circuit 3"}
DESCRIPTIONS = {
    1: "a mix of slow and fast corners",
    2: "a long straight into a hairpin",
    3: "fast and flowing, with a chicane",
}


# ------------------------------------------------------------------ helpers
def _splineinter(xa, ya, da, xb, yb, db):
    """Cubic through (xa,ya) and (xb,yb) with slopes da and db."""
    dx = xb - xa
    A = np.array([[dx**2, dx**3], [2 * dx, 3 * dx**2]])
    b = np.array([yb - ya - da * dx, db - da])
    if abs(np.linalg.det(A)) < 1e-12:
        return np.array([ya, da, 0.0, 0.0])
    c3, c4 = np.linalg.solve(A, b)
    return np.array([ya, da, c3, c4])


def _poly3(coef, x, x0):
    dx = x - x0
    return coef[0] + coef[1] * dx + coef[2] * dx**2 + coef[3] * dx**3


def _arclength_param(pts):
    """Normalised arc length along a polyline, closing it if needed."""
    pts = np.asarray(pts, float)
    d = np.vstack([[0.0, 0.0], np.diff(pts, axis=0)])
    keep = np.hypot(d[:, 0], d[:, 1]) > 1e-9
    keep[0] = True
    pts = pts[keep]
    if not np.allclose(pts[-1], pts[0]):
        pts = np.vstack([pts, pts[0]])
    seg = np.hypot(np.diff(pts[:, 0]), np.diff(pts[:, 1]))
    s = np.concatenate([[0.0], np.cumsum(seg)])
    return s / s[-1], pts[:, 0], pts[:, 1]


def _movmean_wrap(x, k=5):
    pad = k // 2
    xe = np.concatenate([x[-pad:], x, x[:pad]])
    return np.convolve(xe, np.ones(k) / k, mode="valid")


def _resample(pts, n=N_SAMPLES):
    s, xs, ys = _arclength_param(pts)
    sq = np.linspace(0.0, 1.0, n)
    tx, ty = np.interp(sq, s, xs), np.interp(sq, s, ys)
    tx[-1], ty[-1] = tx[0], ty[0]
    return tx, ty


def _uniform(pts, n=N_SAMPLES):
    """Resample a closed polyline at n points equally spaced in arc length."""
    pts = np.asarray(pts, float)
    if not np.allclose(pts[-1], pts[0]):
        pts = np.vstack([pts, pts[:1]])
    seg = np.hypot(np.diff(pts[:, 0]), np.diff(pts[:, 1]))
    s = np.concatenate([[0.0], np.cumsum(seg)])
    sq = np.linspace(0.0, s[-1], n)
    tx, ty = np.interp(sq, s, pts[:, 0]), np.interp(sq, s, pts[:, 1])
    tx[-1], ty[-1] = tx[0], ty[0]
    return tx, ty


# ---------------------------------------------------------------- circuit 1
_SCALE = 0.1
_P = np.array([[542, 744], [978, 950], [883, 417], [40, 286], [229, 823]], float)
_Q = np.array([[635, 922], [978, 550], [341, 144], [40, 756], [433, 719]], float)
_S = np.array([[613, 696], [895, 850], [843, 485], [118, 290], [203, 742]], float)
_V = np.array([[702, 877], [895, 550], [315, 219], [118, 692], [401, 643]], float)
_R = np.array([[824, 1031], [947, 453], [134, 116], [126, 860], [497, 705]], float)
_W = np.array([[822, 942], [873, 504], [200, 190], [155, 759], [497, 612]], float)
_D_SLP = np.array([0.0, 1.0, -0.5, 0.0, 0.0])
_E_SLP = np.array([0.0, 1.0, 0.0, 0.0, 0.0])


def _circuit1():
    p, q, s_, v, r, w = (a * _SCALE for a in (_P, _Q, _S, _V, _R, _W))

    def slopes(a, b, ov):
        d1 = np.zeros(5)
        for i in range(5):
            den = b[i, 0] - a[i, 0]
            d1[i] = 0.0 if abs(den) < 1e-12 else (b[i, 1] - a[i, 1]) / den
        d2 = d1.copy()
        for i, (x, y) in ov.items():
            d1[i], d2[i] = x, y
        return d1, d2

    d1, d2 = slopes(p, q, {1: (4.0, -2.0), 3: (4.0, -4.0)})
    e1, e2 = slopes(s_, v, {1: (4.0, -4.0), 3: (4.0, -4.0)})

    outer, inner = [], []
    for i in range(5):
        j = (i + 1) % 5
        for src, dst, da, db, bag in (
                (q[i], r[i], d1[i], _D_SLP[i], outer),
                (r[i], p[j], _D_SLP[i], d2[j], outer),
                (v[i], w[i], e1[i], _E_SLP[i], inner),
                (w[i], s_[j], _E_SLP[i], e2[j], inner)):
            c = _splineinter(src[0], src[1], da, dst[0], dst[1], db)
            xs = np.linspace(src[0], dst[0], 30)
            bag.append(np.column_stack([xs, _poly3(c, xs, src[0])]))

    sO, xO, yO = _arclength_param(np.vstack(outer))
    sI, xI, yI = _arclength_param(np.vstack(inner))
    u = np.linspace(0, 1, 600)
    xc = 0.5 * (np.interp(u, sO, xO) + np.interp(u, sI, xI))
    yc = 0.5 * (np.interp(u, sO, yO) + np.interp(u, sI, yI))
    xc, yc = _movmean_wrap(xc), _movmean_wrap(yc)
    xc[-1], yc[-1] = xc[0], yc[0]
    return _resample(np.column_stack([xc, yc]))


# ------------------------------------------------------- circuits 2 and 3
#  ("s", nominal length)  or  ("a", radius, turn angle in degrees)
SEGMENTS = {
    2: [("s", 70), ("a", 12, 180), ("s", 34), ("a", 22, -90), ("s", 20),
        ("a", 14, 120), ("s", 16), ("a", 30, -60), ("s", 26),
        ("a", 16, 120), ("s", 10), ("a", 20, 90)],
    3: [("s", 40), ("a", 24, 100), ("s", 10), ("a", 12, -95), ("s", 9),
        ("a", 12, 95), ("s", 26), ("a", 20, 115), ("s", 18),
        ("a", 14, -75), ("s", 14), ("a", 16, 130), ("s", 12), ("a", 22, 90)],
}


def _close(segments, iters=200):
    """Straight lengths that bring the loop back to its starting point."""
    straights = [i for i, s in enumerate(segments) if s[0] == "s"]
    turn_total = sum(s[2] for s in segments if s[0] == "a")
    if abs(abs(turn_total) - 360.0) > 1e-6:
        raise ValueError(f"turn angles sum to {turn_total}, not +/-360")
    L = np.array([segments[i][1] for i in straights], float)

    def closure(L):
        th, pos = 0.0, np.zeros(2)
        jac = np.zeros((2, len(straights)))
        k = 0
        for seg in segments:
            if seg[0] == "s":
                u = np.array([np.cos(th), np.sin(th)])
                pos = pos + L[k] * u
                jac[:, k] = u
                k += 1
            else:
                R, ang = seg[1], np.deg2rad(seg[2])
                sgn = np.sign(ang)
                c = pos + R * sgn * np.array([-np.sin(th), np.cos(th)])
                th += ang
                pos = c - R * sgn * np.array([-np.sin(th), np.cos(th)])
        return pos, jac

    for _ in range(iters):
        err, J = closure(L)
        if np.linalg.norm(err) < 1e-9:
            break
        L = np.maximum(L - np.linalg.lstsq(J, err, rcond=None)[0], 2.0)
    return L, float(np.linalg.norm(closure(L)[0]))


def _walk(segments, L, ds=_DS):
    straights = [i for i, s in enumerate(segments) if s[0] == "s"]
    lut = dict(zip(straights, L))
    th, pos = 0.0, np.zeros(2)
    pts = [pos.copy()]
    for i, seg in enumerate(segments):
        if seg[0] == "s":
            n = max(int(round(lut[i] / ds)), 1)
            u = np.array([np.cos(th), np.sin(th)])
            for j in range(1, n + 1):
                pts.append(pos + u * lut[i] * j / n)
        else:
            R, ang = seg[1], np.deg2rad(seg[2])
            sgn = np.sign(ang)
            n = max(int(round(R * abs(ang) / ds)), 2)
            c = pos + R * sgn * np.array([-np.sin(th), np.cos(th)])
            for j in range(1, n + 1):
                a = th + ang * j / n
                pts.append(c - R * sgn * np.array([-np.sin(a), np.cos(a)]))
            th += ang
        pos = pts[-1].copy()
    return np.array(pts)


def _from_segments(segments):
    L, err = _close(segments)
    if err > 1e-6:
        raise RuntimeError(f"circuit does not close: residual {err:.2e} m")
    tx, ty = _uniform(_walk(segments, L))
    for _ in range(2):                  # round off the arc-straight joints
        tx, ty = _movmean_wrap(tx[:-1], 9), _movmean_wrap(ty[:-1], 9)
        tx, ty = _uniform(np.column_stack([tx, ty]))
    return tx, ty


# -------------------------------------------------------------- public API
def centerline(track_id):
    """Return (tx, ty), the closed centreline of circuit `track_id` in {1,2,3}."""
    if track_id == 1:
        return _circuit1()
    if track_id in SEGMENTS:
        return _from_segments(SEGMENTS[track_id])
    raise ValueError(f"track_id must be 1, 2 or 3, got {track_id!r}")


def boundaries(tx, ty, half=TRACK_WIDTH):
    """Left and right track edges, offset from the centreline by `half`."""
    dx, dy = np.gradient(tx), np.gradient(ty)
    n = np.hypot(dx, dy)
    nx, ny = -dy / n, dx / n
    return tx + half * nx, ty + half * ny, tx - half * nx, ty - half * ny


def normals(tx, ty):
    dx, dy = np.gradient(tx), np.gradient(ty)
    n = np.hypot(dx, dy)
    return np.column_stack([-dy / n, dx / n])


def geometry(tx, ty):
    """Total length and the radius of curvature along the centreline."""
    dx, dy = np.gradient(tx), np.gradient(ty)
    ddx, ddy = np.gradient(dx), np.gradient(dy)
    den = (dx * dx + dy * dy) ** 1.5
    kappa = _movmean_wrap(np.where(den > 1e-12,
                                   np.abs(dx * ddy - dy * ddx) / np.maximum(den, 1e-12),
                                   0.0), 9)
    length = np.hypot(np.diff(tx), np.diff(ty)).sum()
    radius = np.where(kappa > 1e-9, 1.0 / np.maximum(kappa, 1e-9), np.inf)
    return length, radius


def self_intersects(x, y, skip=12):
    """True if a closed polyline crosses itself."""
    n = len(x) - 1
    p = np.column_stack([x[:-1], y[:-1]])
    for i in range(n):
        a1, a2 = p[i], p[(i + 1) % n]
        for j in range(i + skip, n - (skip if i == 0 else 0)):
            b1, b2 = p[j], p[(j + 1) % n]
            d1, d2 = a2 - a1, b2 - b1
            den = d1[0] * d2[1] - d1[1] * d2[0]
            if abs(den) < 1e-12:
                continue
            t = ((b1[0] - a1[0]) * d2[1] - (b1[1] - a1[1]) * d2[0]) / den
            u = ((b1[0] - a1[0]) * d1[1] - (b1[1] - a1[1]) * d1[0]) / den
            if 0 < t < 1 and 0 < u < 1:
                return True
    return False


# ------------------------------------------------------------- export
def export(matlab_path=None, csv_path=None):
    """Write the centrelines out for the Matlab simulator."""
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    mat = os.path.normpath(os.path.join(here, "..", "matlab"))
    if matlab_path is None:
        matlab_path = os.path.join(mat if os.path.isdir(mat) else here, "track_data.m")
    if csv_path is None:
        csv_path = os.path.join(mat if os.path.isdir(mat) else here, "tracks.csv")
    tracks = {k: centerline(k) for k in (1, 2, 3)}
    cols, hdr = [], []
    for k in (1, 2, 3):
        tx, ty = tracks[k]
        cols += [tx, ty]
        hdr += [f"x{k}", f"y{k}"]
    np.savetxt(csv_path, np.column_stack(cols), delimiter=",",
               header=",".join(hdr), comments="", fmt="%.12f")
    with open(matlab_path, "w") as fh:
        fh.write("% Centrelines of the three circuits of the Mario Kart challenge,\n"
                 f"% {N_SAMPLES} samples each, closed (last point = first point).\n"
                 "% Generated by tracks.py -- do not edit by hand.\n\n")
        fh.write("tracks = cell(3,1);\n")
        for k in (1, 2, 3):
            tx, ty = tracks[k]
            fh.write(f"\n% {NAMES[k]} -- {DESCRIPTIONS[k]}\n")
            fh.write(f"tracks{{{k}}}.name = '{NAMES[k]}';\n")
            fh.write(f"tracks{{{k}}}.x = [" + " ".join(f"{v:.12f}" for v in tx) + "];\n")
            fh.write(f"tracks{{{k}}}.y = [" + " ".join(f"{v:.12f}" for v in ty) + "];\n")
    return matlab_path, csv_path


if __name__ == "__main__":
    for k in (1, 2, 3):
        tx, ty = centerline(k)
        L, radius = geometry(tx, ty)
        lx, ly, rx, ry = boundaries(tx, ty)
        bad = self_intersects(lx, ly) or self_intersects(rx, ry)
        print(f"{NAMES[k]:<10s} length {L:6.1f} m   min radius {radius.min():5.1f} m"
              f"   start ({tx[0]:7.2f}, {ty[0]:7.2f})"
              f"   edges cross: {bad}")
    print("wrote %s and %s" % export())
