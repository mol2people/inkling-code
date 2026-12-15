import numpy as np

def bands(point, a, b):
    point = np.asarray(point, dtype=float).ravel()
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    m = point.shape[0]
    lower = np.full(m, np.nan)
    upper = np.full(m, np.nan)
    diff = a - b
    col_ok = np.isfinite(point)
    if not col_ok.any():
        return lower, upper
    good_rows = np.flatnonzero(np.all(np.isfinite(diff[:, col_ok]), axis=1))
    if good_rows.size < 2:
        return lower, upper
    d = diff[good_rows][:, col_ok]
    p = point[col_ok]
    sd = d.std(axis=0, ddof=1)
    row_max = (np.abs(d - p) / sd).max(axis=1)
    mult = np.percentile(row_max, 95)  # type-7 percentile (default linear)
    idx = np.flatnonzero(col_ok)
    lower[idx] = p - mult * sd
    upper[idx] = p + mult * sd
    return lower, upper
