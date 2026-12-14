import numpy as np

def bands(point, a, b):
    """Simultaneous bootstrap bands. Columns with finite point estimates are
    retained; rows with finite a-b on every retained column are kept. The
    common multiplier is the type-7 95th percentile of the row maxima of
    |difference - point| / column SD (ddof=1). Returns point - mult*sd and
    point + mult*sd with NaN for excluded columns, or two all-NaN vectors."""
    point = np.asarray(point, dtype=float)
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    m = point.shape[0]
    lo = np.full(m, np.nan)
    hi = np.full(m, np.nan)
    cols = np.isfinite(point)
    if not cols.any():
        return lo, hi
    d = a[:, cols] - b[:, cols]
    rows = np.all(np.isfinite(d), axis=1)
    d = d[rows]
    if d.shape[0] < 2:
        return lo, hi
    sd = d.std(axis=0, ddof=1)
    pc = point[cols]
    dev = np.abs(d - pc) / sd
    stat = dev.max(axis=1)
    mult = np.percentile(stat, 95)  # type 7 linear interpolation
    lo[cols] = pc - mult * sd
    hi[cols] = pc + mult * sd
    return lo, hi