<!-- profile=gemma4-26b-a4b-ck qid=3 ts=2026-12-16T00:00:00Z -->
<!-- answer -->
import numpy as np

def paired_diff(point_a, point_b, A, B):
    if point_a.ndim != 1 or point_b.ndim != 1 or len(point_a) != len(point_b):
        raise ValueError("point_a and point_b must be 1-D and equal-length")
    if A.ndim != 2 or B.ndim != 2 or A.shape != B.shape or A.shape[1] != len(point_a):
        raise ValueError("A and B must be 2-D with shape (nb, m) matching point vectors")
    m = len(point_a)
    finite_cols_mask = np.isfinite(point_a) & np.isfinite(point_b)
    diff = point_a[finite_cols_mask] - point_b[finite_cols_mask]
    row_mask = np.any(np.isfinite(A), axis=1) & np.any(np.isfinite(B), axis=1)
    A_kept = A[row_mask]
    B_kept = B[row_mask]
    nb_kept = len(A_kept)
    if nb_kept == 0 or not np.any(finite_cols_mask):
        return diff, np.full(len(diff), np.nan), np.full(len(diff), np.nan), 0
    A_kept_cols = A_kept[:, finite_cols_mask]
    B_kept_cols = B_kept[:, finite_cols_mask]
    diff_mat = A_kept_cols - B_kept_cols
    lo = np.full(len(diff), np.nan)
    hi = np.full(len(diff), np.nan)
    for j in range(len(diff)):
        col = diff_mat[:, j]
        valid_elements = col[np.isfinite(col)]
        if len(valid_elements) > 0:
            lo[j] = np.percentile(valid_elements, 2.5, method='linear')
            hi[j] = np.percentile(valid_elements, 97.5, method='linear')
    return diff, lo, hi, nb_kept
