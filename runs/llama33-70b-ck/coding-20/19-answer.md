<!-- profile=llama33-70b-ck qid=19 ts=2026-12-16T00:32:22+01:00 -->
<!-- answer -->
import numpy as np


def bands(point, a, b):
    """Return lower and upper simultaneous bootstrap bands."""
    point = np.asarray(point, dtype=np.float64)
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)

    m = point.shape[0]
    lower = np.full(m, np.nan, dtype=np.float64)
    upper = np.full(m, np.nan, dtype=np.float64)

    cols = np.isfinite(point)
    if not np.any(cols):
        return lower, upper

    with np.errstate(invalid="ignore"):
        diff = a - b
    d = diff[:, cols]
    rows = np.all(np.isfinite(d), axis=1)
    if np.count_nonzero(rows) < 2:
        return lower, upper

    d = d[rows]
    sd = np.std(d, axis=0, ddof=1)
    retained_point = point[cols]
    row_max = np.max(np.abs(d - retained_point) / sd, axis=1)
    multiplier = np.quantile(row_max, 0.95, method="linear")

    lower[cols] = retained_point - multiplier * sd
    upper[cols] = retained_point + multiplier * sd
    return lower, upper
