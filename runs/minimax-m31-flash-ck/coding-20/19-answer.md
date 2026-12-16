<!-- profile=minimax-m31-flash-ck qid=19 ts=2026-12-16T00:52:49+01:00 -->
<!-- answer -->
import numpy as np


def bands(point, a, b):
    """Simultaneous bands for a point contrast from paired bootstrap draws.

    Columns with a finite point estimate are retained, then rows whose
    difference a - b is finite on every retained column.  With fewer than two
    surviving rows (or no surviving column) two all-NaN vectors are returned.
    Otherwise the sample SD (ddof=1) of the surviving differences gives one
    column SD per retained column, the row maxima of |difference - point| / SD
    are formed, and the type-7 95th percentile of those maxima is a single
    common multiplier applied to point +/- multiplier * SD.

    Cost is O(B m) time and memory.
    """
    point = np.asarray(point, dtype=np.float64)
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)

    m = point.size
    keep = np.isfinite(point)
    if not np.any(keep):
        return np.full(m, np.nan), np.full(m, np.nan)

    diff_all = a - b
    rows = np.all(np.isfinite(diff_all[:, keep]), axis=1)
    if int(np.count_nonzero(rows)) < 2:
        return np.full(m, np.nan), np.full(m, np.nan)

    d = diff_all[np.ix_(rows, keep)]              # (B', m')
    sd = np.std(d, axis=0, ddof=1)                # column SDs of the differences
    with np.errstate(invalid='ignore', divide='ignore'):
        dev = np.abs(d - point[keep]) / sd
    dev = np.where(np.isfinite(dev), dev, 0.0)
    mult = float(np.percentile(np.max(dev, axis=1), 95.0, method='linear'))

    lo = np.full(m, np.nan)
    hi = np.full(m, np.nan)
    lo[keep] = point[keep] - mult * sd
    hi[keep] = point[keep] + mult * sd
    return lo, hi
