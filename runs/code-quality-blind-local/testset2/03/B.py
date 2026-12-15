import numpy as np


def paired_diff(point_a, point_b, A, B):
    """
    Paired bootstrap column-difference percentiles.

    Returns (lower, upper, n_kept_rows): the type-7 2.5% and 97.5%
    percentiles (NaN tolerated within a column) of A - B down each column
    over kept rows/columns, plus the number of kept rows. Kept columns are
    those where both point values are finite; diff = point_a - point_b there.
    Kept rows are those with >=1 finite value in A and >=1 finite value in B.
    If no column or row survives, returns 0 kept rows and NaN bounds of the
    length of diff. Inputs are left untouched.

    Complexity is O(nb * m) time and O(nb * m) temporary memory; no sorting of
    the full array is performed beyond the per-column sort. All percentile
    computations are done explicitly so all-NaN columns produce NaN without
    warnings.
    """
    pa = np.asarray(point_a, dtype=float)
    pb = np.asarray(point_b, dtype=float)
    A = np.asarray(A, dtype=float)
    B = np.asarray(B, dtype=float)

    if pa.ndim != 1 or pb.ndim != 1:
        raise ValueError("point vectors must be 1-D")
    if pa.shape[0] != pb.shape[0]:
        raise ValueError("point vectors must have equal length")
    m = pa.shape[0]
    if A.ndim != 2 or B.ndim != 2:
        raise ValueError("matrices must be 2-D")
    if A.shape != B.shape:
        raise ValueError("matrices must have identical shape")
    if A.shape[1] != m:
        raise ValueError("matrices must have m columns")

    keep_cols = np.isfinite(pa) & np.isfinite(pb)
    diff = pa[keep_cols] - pb[keep_cols]

    keep_rows = np.isfinite(A).any(axis=1) & np.isfinite(B).any(axis=1)
    n_rows = int(keep_rows.sum())

    nd = diff.shape[0]
    lower = np.full(nd, np.nan)
    upper = np.full(nd, np.nan)

    if n_rows == 0 or nd == 0:
        return lower, upper, 0

    A_k = A[keep_rows][:, keep_cols]
    B_k = B[keep_rows][:, keep_cols]
    C = A_k - B_k

    for j in range(nd):
        v = C[:, j]
        v = v[np.isfinite(v)]
        n = v.size
        if n == 0:
            continue
        v = np.sort(v)
        for p, out in ((0.025, lower), (0.975, upper)):
            h = (n - 1) * p
            i = int(np.floor(h))
            f = h - i
            hi = i + 1 if i < n - 1 else n - 1
            out[j] = v[i] * (1.0 - f) + v[hi] * f

    return lower, upper, n_rows
