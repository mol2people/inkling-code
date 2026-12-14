import numpy as np

def bands(point, a, b):
    point = np.asarray(point, dtype=float)
    with np.errstate(invalid='ignore', over='ignore'):
        d = np.asarray(a, dtype=float) - np.asarray(b, dtype=float)
    m = point.shape[0]
    lo = np.full(m, np.nan)
    hi = np.full(m, np.nan)
    cols = np.isfinite(point)
    if not cols.any():
        return lo, hi
    dc = d[:, cols]
    rows = np.all(np.isfinite(dc), axis=1)
    if rows.sum() < 2:
        return lo, hi
    dc = dc[rows]
    pc = point[cols]
    sd = np.std(dc, axis=0, ddof=1)
    mx = np.max(np.abs(dc - pc) / sd, axis=1)
    k = np.percentile(mx, 95)
    lo[cols] = pc - k * sd
    hi[cols] = pc + k * sd
    return lo, hi