<!-- profile=opus55-medium qid=19 wall=26 completion_tokens=1500 rounds=4 execs=2 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:45:29Z -->

<!-- tool transcript (not submitted) -->
d=a-b (errstate guards inf-inf / overflow warnings); retain finite-point columns; keep rows finite on all retained columns; <2 rows or no columns -> NaN pair. SD ddof=1, row max of |d-point|/sd, np.percentile 95 (linear = type 7), point +- k*sd in retained columns, NaN elsewhere. Tested vs loop reference with hand type-7 quantile (exact match), NaN in excluded column not dropping row, all-NaN point, <2 surviving rows, inf-inf and 1e308-(-1e308) under warnings-as-errors (first run would have warned; fixed).

<!-- answer -->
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
