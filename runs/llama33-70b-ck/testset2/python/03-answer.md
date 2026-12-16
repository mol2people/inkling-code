<!-- profile=llama33-70b-ck qid=3 ts=2026-12-16T00:34:25+01:00 -->
<!-- answer -->
import warnings
import numpy as np


def paired_diff(point_a, point_b, A, B):
    pa = np.asarray(point_a)
    pb = np.asarray(point_b)
    A_arr = np.asarray(A)
    B_arr = np.asarray(B)
    if pa.ndim != 1 or pb.ndim != 1 or pa.shape[0] != pb.shape[0]:
        raise ValueError("point vectors must be 1-D and equal-length")
    if (A_arr.ndim != 2 or B_arr.ndim != 2 or
            A_arr.shape != B_arr.shape or A_arr.shape[1] != pa.shape[0]):
        raise ValueError("bootstrap matrices must be 2-D with matching shape and columns")

    pa = np.asarray(point_a, dtype=np.float64)
    pb = np.asarray(point_b, dtype=np.float64)
    A_f = np.asarray(A, dtype=np.float64)
    B_f = np.asarray(B, dtype=np.float64)

    keep_cols = np.isfinite(pa) & np.isfinite(pb)
    diff = pa[keep_cols] - pb[keep_cols]

    rows_keep = np.isfinite(A_f).any(axis=1) & np.isfinite(B_f).any(axis=1)
    nb = int(rows_keep.sum())
    if nb == 0 or diff.size == 0:
        nan_bounds = np.full(diff.shape, np.nan, dtype=np.float64)
        return diff, nan_bounds, nan_bounds.copy(), 0

    A_sel = A_f[rows_keep][:, keep_cols]
    B_sel = B_f[rows_keep][:, keep_cols]
    D = A_sel - B_sel
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        lo = np.nanpercentile(D, 2.5, axis=0, method="linear")
        hi = np.nanpercentile(D, 97.5, axis=0, method="linear")
    return diff, lo, hi, nb
