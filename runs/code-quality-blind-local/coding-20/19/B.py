import numpy as np


def bands(point, a, b):
    point = np.asarray(point, dtype=float).reshape(-1)
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    m = point.size
    all_nan = np.full(m, np.nan)
    keep_cols = np.isfinite(point)
    if not np.any(keep_cols):
        return all_nan.copy(), all_nan.copy()
    diff = a - b
    keep_rows = np.all(np.isfinite(diff[:, keep_cols]), axis=1)
    if keep_rows.sum() < 2:
        return all_nan.copy(), all_nan.copy()
    d = diff[keep_rows][:, keep_cols]
    p = point[keep_cols]
    sd = np.std(d, axis=0, ddof=1)
    row_max = np.max(np.abs(d - p) / sd, axis=1)
    mult = np.percentile(row_max, 95.0, method='linear')
    lower = p - mult * sd
    upper = p + mult * sd
    out_lower = np.full(m, np.nan)
    out_upper = np.full(m, np.nan)
    out_lower[keep_cols] = lower
    out_upper[keep_cols] = upper
    return out_lower, out_upper
