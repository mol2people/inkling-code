import numpy as np


def bands(point, a, b):
    """Return (lower, upper) pointwise exclusion/band vectors.

    Keep columns with finite point; keep rows whose (a - b) is finite on every
    retained column. If fewer than two rows or no columns survive, return two
    length-m all-NaN arrays. Otherwise compute column SDs (ddof=1) of surviving
    differences and a common type-7 95% multiplier from the per-row maxima of
    |difference - point| / SD, and return point +/- multiplier*SD (NaN for
    excluded columns).
    """
    point = np.asarray(point, dtype=float)
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    m = point.shape[-1]
    lower = np.full(m, np.nan)
    upper = np.full(m, np.nan)
    col_ok = np.isfinite(point)
    if not col_ok.any():
        return lower, upper
    j = np.nonzero(col_ok)[0]
    diff = a[:, j] - b[:, j]
    rows = np.nonzero(np.all(np.isfinite(diff), axis=1))[0]
    if rows.size < 2:
        return lower, upper
    d = diff[rows]
    sd = d.std(axis=0, ddof=1)
    dev = np.abs(d - point[j]) / sd
    rowmax = dev.max(axis=1)
    x = np.sort(rowmax)
    n = x.size
    h = 0.95 * (n - 1) + 1.0
    if h <= 1.0:
        mult = x[0]
    elif h >= n:
        mult = x[-1]
    else:
        lo_idx = int(np.floor(h))
        frac = h - lo_idx
        mult = x[lo_idx - 1] + frac * (x[lo_idx] - x[lo_idx - 1])
    lower[j] = point[j] - mult * sd
    upper[j] = point[j] + mult * sd
    return lower, upper
