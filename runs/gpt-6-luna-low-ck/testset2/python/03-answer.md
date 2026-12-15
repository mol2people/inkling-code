<!-- profile=gpt-6-luna-low-ck qid=3 ts=2026-12-15T13:31:42+01:00 -->
<!-- answer -->
import numpy as np

def paired_diff(point_a, point_b, A, B):
    point_a = np.asarray(point_a)
    point_b = np.asarray(point_b)
    A = np.asarray(A)
    B = np.asarray(B)
    if point_a.ndim != 1 or point_b.ndim != 1 or point_a.shape != point_b.shape:
        raise ValueError('point vectors must be one-dimensional and equal-length')
    if A.ndim != 2 or B.ndim != 2 or A.shape != B.shape or A.shape[1] != point_a.size:
        raise ValueError('bootstrap matrices must have matching shapes')
    columns = np.isfinite(point_a) & np.isfinite(point_b)
    diff = point_a[columns] - point_b[columns]
    row_mask = np.any(np.isfinite(A), axis=1) & np.any(np.isfinite(B), axis=1)
    draws = A[row_mask][:, columns] - B[row_mask][:, columns]
    nb, m = draws.shape
    lo = np.full(m, np.nan, dtype=np.float64)
    hi = np.full(m, np.nan, dtype=np.float64)
    for j in range(m):
        values = draws[:, j]
        values = values[np.isfinite(values)]
        if values.size:
            lo[j], hi[j] = np.quantile(values, [0.025, 0.975], method='linear')
    if nb == 0 or m == 0:
        nb = 0
        lo.fill(np.nan)
        hi.fill(np.nan)
    return diff, lo, hi, nb
