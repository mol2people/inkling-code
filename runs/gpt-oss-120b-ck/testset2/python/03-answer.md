<!-- profile=gpt-oss-120b-ck qid=3 ts=2026-12-16T15:08:00 -->
<!-- answer -->
import numpy as np

def paired_diff(point_a, point_b, A, B):
    """Paired bootstrap difference statistics.
    Returns (diff, lo, hi, nb_rows_kept).
    """
    point_a = np.asarray(point_a, dtype=np.float64)
    point_b = np.asarray(point_b, dtype=np.float64)
    A = np.asarray(A, dtype=np.float64)
    B = np.asarray(B, dtype=np.float64)
    if point_a.ndim != 1 or point_b.ndim != 1:
        raise ValueError('point vectors must be 1-D')
    if point_a.shape != point_b.shape:
        raise ValueError('point vectors must have equal length')
    if A.ndim != 2 or B.ndim != 2 or A.shape != B.shape:
        raise ValueError('bootstrap matrices must be 2-D with matching shape')
    n = point_a.shape[0]
    if A.shape[1] != n:
        raise ValueError('bootstrap matrices columns must match point length')
    # keep columns where both points are finite
    col_mask = np.isfinite(point_a) & np.isfinite(point_b)
    if not np.any(col_mask):
        return np.empty(0), np.full(0, np.nan), np.full(0, np.nan), 0
    diff = point_a[col_mask] - point_b[col_mask]
    # keep rows with at least one finite in each matrix
    row_mask = (np.isfinite(A).any(axis=1)) & (np.isfinite(B).any(axis=1))
    kept_rows = row_mask.sum()
    if kept_rows == 0:
        lo = np.full(diff.shape, np.nan)
        hi = np.full(diff.shape, np.nan)
        return diff, lo, hi, 0
    A_kept = A[row_mask][:, col_mask]
    B_kept = B[row_mask][:, col_mask]
    diff_mat = A_kept - B_kept
    lo = np.nanpercentile(diff_mat, 2.5, axis=0, method='linear')
    hi = np.nanpercentile(diff_mat, 97.5, axis=0, method='linear')
    return diff, lo, hi, kept_rows
