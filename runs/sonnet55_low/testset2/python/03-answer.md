<!-- profile=sonnet55_low qid=3 wall=10 completion_tokens=700 rounds=1 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:39:14Z -->

<!-- tool transcript (not submitted) -->
Validation by ndim/shape -> ValueError. Columns kept where both points finite; rows kept where A row has a finite value and B row has a finite value (read over the full row, before column restriction - the spec is ambiguous here). nanpercentile only on columns with at least one finite value, so no all-NaN warning (tested with warnings as errors). Checked manual percentiles, no-row/no-column cases, all invalid shapes.

<!-- answer -->
import numpy as np

def paired_diff(point_a, point_b, A, B):
    point_a = np.asarray(point_a, dtype=float)
    point_b = np.asarray(point_b, dtype=float)
    A = np.asarray(A, dtype=float)
    B = np.asarray(B, dtype=float)
    if point_a.ndim != 1 or point_b.ndim != 1 or point_a.shape != point_b.shape:
        raise ValueError("point vectors must be 1-D and equal length")
    m = point_a.shape[0]
    if A.ndim != 2 or B.ndim != 2 or A.shape != B.shape or A.shape[1] != m:
        raise ValueError("bootstrap matrices must be 2-D with shape (nb, m)")
    cols = np.isfinite(point_a) & np.isfinite(point_b)
    diff = point_a[cols] - point_b[cols]
    rows = np.isfinite(A).any(axis=1) & np.isfinite(B).any(axis=1)
    nb = int(rows.sum())
    lo = np.full(diff.shape, np.nan)
    hi = np.full(diff.shape, np.nan)
    if nb == 0 or diff.size == 0:
        return diff, lo, hi, 0
    D = A[np.ix_(rows, cols)] - B[np.ix_(rows, cols)]
    ok = ~np.isnan(D).all(axis=0)
    if ok.any():
        q = np.nanpercentile(D[:, ok], [2.5, 97.5], axis=0, method='linear')
        lo[ok], hi[ok] = q[0], q[1]
    return diff, lo, hi, nb
