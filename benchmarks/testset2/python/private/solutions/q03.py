import warnings

import numpy as np


def paired_diff(point_a, point_b, A, B):
    pa = np.asarray(point_a, dtype=np.float64)
    pb = np.asarray(point_b, dtype=np.float64)
    A = np.asarray(A, dtype=np.float64)
    B = np.asarray(B, dtype=np.float64)
    if pa.ndim != 1 or pb.ndim != 1 or pa.size != pb.size:
        raise ValueError("point vectors must be equal-length 1-D arrays")
    if A.ndim != 2 or B.ndim != 2 or A.shape != B.shape or A.shape[1] != pa.size:
        raise ValueError("bootstrap matrices must share shape (nb, m)")
    keep_row = np.isfinite(A).any(axis=1) & np.isfinite(B).any(axis=1)
    keep_col = np.isfinite(pa) & np.isfinite(pb)
    diff = pa[keep_col] - pb[keep_col]
    nb = int(np.count_nonzero(keep_row))
    if nb == 0 or diff.size == 0:
        nan = np.full(diff.size, np.nan)
        return diff, nan, nan.copy(), 0
    D = A[keep_row][:, keep_col] - B[keep_row][:, keep_col]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", category=RuntimeWarning)
        lo, hi = np.nanpercentile(D, [2.5, 97.5], axis=0)
    return diff, np.asarray(lo), np.asarray(hi), nb
