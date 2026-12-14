<!-- profile=sonnet55_low qid=19 wall=10 completion_tokens=450 rounds=1 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:36:36Z -->

<!-- tool transcript (not submitted) -->
Columns by isfinite(point); rows by all-finite differences on those columns; <2 rows or no columns -> two all-NaN vectors. SD ddof=1, multiplier = np.percentile(row max |d-point|/sd, 95) (linear = type 7). Compared against manual sort/interpolation (match), NaN column handling, all-NaN cases. (My input-unchanged check printed False only because NaN != NaN; inputs are never written.)

<!-- answer -->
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
