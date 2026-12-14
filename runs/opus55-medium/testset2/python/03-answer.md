<!-- profile=opus55-medium qid=3 wall=27 completion_tokens=2200 rounds=3 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:47:04Z -->

<!-- tool transcript (not submitted) -->
Shape validation -> ValueError. Columns: both points finite. Rows: >=1 finite in A and >=1 finite in B over the full row (interpretation: row filter is independent of column filter). D = A-B on kept block under errstate; own type-7 percentile on column-sorted D using per-column non-NaN counts (NaN sorts last) so all-NaN columns give NaN silently. Tested vs np.nanpercentile (match), all-NaN column under warnings-as-errors, inf entry, no rows/no cols, nb=1, four invalid-shape cases, input preservation.

<!-- answer -->
import numpy as np


def _pct7(x, p):
    # x: (k, c) sorted ascending with NaN at the end; cnt: non-NaN count per column
    cnt = np.sum(~np.isnan(x), axis=0)
    out = np.full(x.shape[1], np.nan)
    ok = cnt > 0
    if not ok.any():
        return out
    cols = np.flatnonzero(ok)
    h = (cnt[ok] - 1) * (p / 100.0)
    lo = np.floor(h).astype(np.intp)
    hi = np.minimum(lo + 1, cnt[ok] - 1)
    f = h - lo
    xl = x[lo, cols]
    xh = x[hi, cols]
    with np.errstate(invalid='ignore'):
        v = xl + f * (xh - xl)
    v = np.where((f == 0) | (xl == xh), xl, v)
    out[ok] = v
    return out


def paired_diff(point_a, point_b, A, B):
    pa = np.asarray(point_a)
    pb = np.asarray(point_b)
    A = np.asarray(A)
    B = np.asarray(B)
    if pa.ndim != 1 or pb.ndim != 1 or pa.shape != pb.shape:
        raise ValueError("point vectors must be 1-D and equal length")
    m = pa.shape[0]
    if A.ndim != 2 or B.ndim != 2 or A.shape != B.shape or A.shape[1] != m:
        raise ValueError("bootstrap matrices must be 2-D with shape (nb, m)")
    pa = pa.astype(float)
    pb = pb.astype(float)
    A = A.astype(float)
    B = B.astype(float)
    cols = np.isfinite(pa) & np.isfinite(pb)
    diff = pa[cols] - pb[cols]
    rows = np.any(np.isfinite(A), axis=1) & np.any(np.isfinite(B), axis=1)
    nb = int(rows.sum())
    k = diff.size
    if nb == 0 or k == 0:
        return diff, np.full(k, np.nan), np.full(k, np.nan), 0
    with np.errstate(invalid='ignore', over='ignore'):
        D = A[np.ix_(rows, cols)] - B[np.ix_(rows, cols)]
    D = np.sort(D, axis=0)
    return diff, _pct7(D, 2.5), _pct7(D, 97.5), nb
