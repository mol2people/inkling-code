import numpy as np

def rcs_d2(x, knots):
    x = np.asarray(x, dtype=float).ravel()
    k0, k1, c, d = (float(k) for k in knots)
    out = np.full((x.shape[0], 2), np.nan)
    ok = np.isfinite(x)
    xc = np.minimum(x[ok], d)                       # clamp: x >= d gives exact zeros
    den = (d - k0) ** 2
    tail = (d - xc) / (d - c)                       # on [c, d] the bracket collapses to (c-u)(d-x)/(d-c)
    for j, u in enumerate((k0, k1)):
        below = np.maximum(xc - u, 0.0)             # x < c: only the first term is active
        mid = (c - u) * tail
        out[ok, j] = 6.0 * np.where(xc < c, below, mid) / den
    return out