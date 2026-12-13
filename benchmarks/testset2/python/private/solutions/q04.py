import numpy as np


def rcs_d2(x, knots):
    k = np.asarray(knots, dtype=np.float64)
    a, b, c, d = (float(k[0]), float(k[1]), float(k[2]), float(k[3]))
    x = np.asarray(x, dtype=np.float64)
    n = x.size
    out = np.empty((n, 2), dtype=np.float64)
    finite = np.isfinite(x)
    xc = np.where(finite, np.minimum(x, d), 0.0)
    norm = (d - a) ** 2
    for j in range(2):
        u = a if j == 0 else b
        h = np.maximum(xc - u, 0.0)
        h -= (d - u) / (d - c) * np.maximum(xc - c, 0.0)
        h += (c - u) / (d - c) * np.maximum(xc - d, 0.0)
        col = 6.0 * h / norm
        col[~finite] = np.nan
        out[:, j] = col
    return out
