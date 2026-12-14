<!-- profile=qwen38-27b-ck qid=19 wall=300 completion_tokens=2400 rounds=1 execs=2 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T00:47:00+00:00 -->

<!-- tool transcript (not submitted) -->
```
Kept columns = finite point entries; kept rows = finite (a-b) on every kept
column; if <2 rows or 0 columns -> two all-NaN length-m vectors. Column SD
ddof=1 on surviving differences; per-row statistic = max over kept columns of
|d - point|/SD; multiplier = 95th percentile with numpy's default linear
interpolation (Hyndman-Fan type 7). Bands = point +/- mult*SD, NaN elsewhere.
Verified against an independent Python-loop reference on 20 random cases plus
NaN-column, NaN-row, fewer-than-2-rows, and no-columns cases; confirmed
np.percentile type-7 value (4.8 on 1..5).
```

<!-- answer -->
import numpy as np

def bands(point, a, b):
    """Simultaneous bootstrap bands for a length-m point contrast.

    Keeps columns with finite point and rows with finite a-b on all kept
    columns; returns two all-NaN vectors if <2 rows or no columns survive.
    Otherwise the common multiplier is the type-7 95th percentile (numpy
    linear) of the per-row maxima of |a-b-point|/SD over kept columns, with
    SD the ddof=1 column standard deviation of the surviving differences.
    """
    point = np.asarray(point, dtype=np.float64)
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    m = point.size
    d = a - b

    J = np.where(np.isfinite(point))[0]
    if J.size == 0:
        nv = np.full(m, np.nan)
        return nv.copy(), nv.copy()

    row_ok = np.all(np.isfinite(d[:, J]), axis=1)
    I = np.where(row_ok)[0]
    if I.size < 2:
        nv = np.full(m, np.nan)
        return nv.copy(), nv.copy()

    dsub = d[I][:, J]
    sd = np.std(dsub, axis=0, ddof=1)
    scaled = np.abs(dsub - point[J][None, :]) / sd[None, :]
    rmax = scaled.max(axis=1)
    mult = np.percentile(rmax, 95.0)   # type 7 (linear interpolation)

    lower = np.full(m, np.nan)
    upper = np.full(m, np.nan)
    lower[J] = point[J] - mult * sd
    upper[J] = point[J] + mult * sd
    return lower, upper
