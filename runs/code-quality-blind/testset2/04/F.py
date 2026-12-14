import numpy as np


def rcs_d2(x, knots):
    """Analytic second derivative (len(x), 2) of the restricted cubic spline
    basis built from u = knots[j] (j = 0, 1), c = knots[2], d = knots[3]:
    6*(max(x-u,0) - (d-u)/(d-c)*max(x-c,0) + (c-u)/(d-c)*max(x-d,0))/(d-k0)^2.
    Finite x are clamped to at most d before evaluation; NaN and infinities
    propagate to NaN; empty and singleton x supported."""
    xa = np.asarray(x, dtype=float).ravel()
    kk = np.asarray(knots, dtype=float).ravel()
    k0, k1, c, d = kk[0], kk[1], kk[2], kk[3]
    xf = np.where(np.isfinite(xa), xa, np.nan)
    xd = np.minimum(xf, d)                    # clamp finite x at d; NaN kept
    dc = d - c
    norm = (d - k0) ** 2
    out = np.empty((xa.size, 2), dtype=float)
    for j, u in enumerate((k0, k1)):
        t1 = np.maximum(xd - u, 0.0)
        t2 = (d - u) / dc * np.maximum(xd - c, 0.0)
        t3 = (c - u) / dc * np.maximum(xd - d, 0.0)
        col = 6.0 * (t1 - t2 + t3) / norm
        col = np.where(xd >= d, 0.0, col)     # exactly zero at and beyond d
        out[:, j] = col
    return out