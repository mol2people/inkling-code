<!-- profile=inkling-pi qid=19 wall=66.9s completion_tokens=4034 rounds=3 execs=2 mode=agentic repl=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T05:43:17 -->
<!-- tool transcript (not submitted) -->
```
>>> import numpy as np

def bands(point, a, b):
    point = np.asarray(point, dtype=float)
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    m = point.shape[-1]
    col_ok = np.isfinite(point)
    lower = np.full(m, np.nan)
    upper = np.full(m, np.nan)
    if not col_ok.any():
        return lower, upper
    j = np.nonzero(col_ok)[0]
    diff = a[:, j] - b[:, j]
    row_ok = np.all(np.isfinite(diff), axis=1)
    rows = np.nonzero(row_ok)[0]
    if rows.size < 2:
        return lower, upper
    d = diff[rows]
    sd = d.std(axis=0, ddof=1)
    dev = np.abs(d - point[j]) / sd
    rowmax = dev.max(axis=1)
    x = np.sort(rowmax)
    n = x.size
    p = 0.95
    h = (n - 1) * p + 1.0
    lo = int(np.floor(h))
    if h <= 1.0:
        mult = x[0]
    elif h >= n:
        mult = x[-1]
    else:
        frac = h - lo
        mult = x[lo - 1] + frac * (x[lo] - x[lo - 1])
    lower[j] = point[j] - mult * sd
    upper[j] = point[j] + mult * sd
    return lower, upper

rng = np.random.default_rng(0)
m = 5
B = 100
point = rng.normal(size=m)
a = rng.normal(size=(B, m))
b = rng.normal(size=(B, m))
lo, hi = bands(point, a, b)

# reference implementation
diff = a - b
sd = diff.std(axis=0, ddof=1)
dev = np.abs(diff - point) / sd
rowmax = dev.max(axis=1)
mult = np.percentile(rowmax, 95, method='linear')
print("multiplier ours:", np.corrcoef([1], [1])[0,0] if False else np.nan, mult)
print("sd", sd)

# check match of multiplier
print(np.percentile(rowmax, 95, method='linear'))

# excluded column demo
point2 = point.copy(); point2[0] = np.nan
lo2, hi2 = bands(point2, a, b)
print(lo2, hi2)

multiplier ours: nan 2.767526083258011
sd [1.28441092 1.38278672 1.32076681 1.55012207 1.35200957]
2.767526083258011
[        nan -3.86635532 -2.92634145 -4.08124365 -4.18680535] [       nan 3.60214559 4.20718675 4.29104389 3.1154666 ]

>>> import numpy as np
# edge cases
point = np.array([1.0, np.nan, np.inf])
a = np.random.default_rng(1).normal(size=(4,3))
b = np.random.default_rng(2).normal(size=(4,3))
a[0,2] = np.nan
lo, hi = bands(point, a, b)
print(lo); print(hi)

# only 1 finite row survives
point = np.array([1.0])
a = np.array([[1.1],[np.nan],[2.0]])
b = np.array([[0.9],[1.0],[np.nan]])
lo, hi = bands(point, a, b)
print(lo, hi)

# all point NaN
lo, hi = bands(np.array([np.nan, np.nan]), np.ones((3,2)), np.ones((3,2)))
print(lo, hi)

# all points finite, diffs all finite, n==2
point = np.array([0.0])
a = np.array([[0.5],[2.5]])
b = np.array([[0.5-0.1],[0.5]])  # diffs: 0.1, 2.0
lo, hi = bands(point, a, b)
print(lo, hi)

[-0.15632122         nan         nan]
[2.15632122        nan        nan]
[nan] [nan]
[nan nan] [nan nan]
[-1.905] [1.905]

```
<!-- answer -->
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
