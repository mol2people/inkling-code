<!-- profile=dsv41-flash-ck qid=19 wall=190 completion_tokens=240 rounds=2 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:34:45Z -->

<!-- tool transcript (not submitted) -->
```
Read prompt. Retained finite point columns, kept rows with finite a-b on all retained columns,
computed ddof=1 column SDs, row maxima of |D - point|/SD, type-7 95th percentile via
np.percentile(..., method='linear'), and returned point +/- mult*SD with NaN on excluded columns.
Tested NaN columns/rows, <2 surviving rows, all-NaN point, separate output vectors, input preservation.
```

<!-- answer -->
import numpy as np


def bands(point, a, b):
    """Return simultaneous bootstrap bands point +/- multiplier * column SD.

    Complexity: O(B m) time and O(B m) memory for the retained difference matrix.
    The multiplier is the type-7 95th percentile of row maxima; excluded columns are NaN.
    """
    point = np.asarray(point, dtype=np.float64)
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    m = point.size
    nan_vec = np.full(m, np.nan, dtype=np.float64)
    keep = np.isfinite(point)
    if not np.any(keep):
        return nan_vec, nan_vec.copy()
    diff = a - b
    row_ok = np.all(np.isfinite(diff[:, keep]), axis=1)
    nb = int(np.count_nonzero(row_ok))
    if nb < 2:
        return nan_vec, nan_vec.copy()
    D = diff[row_ok][:, keep]
    sd = np.std(D, axis=0, ddof=1)
    pv = point[keep]
    dev = np.abs(D - pv[None, :]) / sd[None, :]
    rowmax = np.max(dev, axis=1)
    mult = np.percentile(rowmax, 95.0, method="linear")
    lo = nan_vec.copy()
    hi = nan_vec.copy()
    lo[keep] = pv - mult * sd
    hi[keep] = pv + mult * sd
    return lo, hi
