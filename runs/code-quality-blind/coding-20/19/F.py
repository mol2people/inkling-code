import numpy as np

def bands(point, a, b):
    point = np.asarray(point, dtype=float)
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    m = point.shape[0]
    cols = np.isfinite(point)
    nan = lambda: (np.full(m, np.nan), np.full(m, np.nan))
    if not cols.any():
        return nan()
    d = a[:, cols] - b[:, cols]
    d = d[np.isfinite(d).all(axis=1)]
    if d.shape[0] < 2:
        return nan()
    sd = d.std(axis=0, ddof=1)
    p = point[cols]
    mult = np.percentile((np.abs(d - p) / sd).max(axis=1), 95)
    lo = np.full(m, np.nan)
    hi = np.full(m, np.nan)
    lo[cols] = p - mult * sd
    hi[cols] = p + mult * sd
    return lo, hi