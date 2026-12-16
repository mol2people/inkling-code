<!-- profile=minimax-m31-flash-ck qid=3 ts=2026-12-16T00:52:49+01:00 -->
<!-- answer -->
import warnings

import numpy as np


def paired_diff(point_a, point_b, A, B):
    """Paired bootstrap differences with percentile intervals.

    The point vectors must be 1-D and of equal length and the bootstrap
    matrices must be 2-D with shape (nb, m) for that length, otherwise
    ValueError is raised.  Columns survive when both point values are finite
    and rows survive when they hold at least one finite value in A and one in
    B; the difference A - B of the surviving rows and columns is returned
    together with the type-7 2.5% and 97.5% percentiles of each column
    (NaN entries ignored) and the number of surviving rows.

    All-NaN columns yield NaN bounds without emitting a warning.  Cost is
    O(nb m) time and memory; the inputs are not modified.
    """
    pa = np.asarray(point_a, dtype=np.float64)
    pb = np.asarray(point_b, dtype=np.float64)
    A = np.asarray(A, dtype=np.float64)
    B = np.asarray(B, dtype=np.float64)

    if pa.ndim != 1 or pb.ndim != 1 or pa.shape != pb.shape:
        raise ValueError('point vectors must be 1-D and of equal length')
    if A.ndim != 2 or B.ndim != 2 or A.shape != B.shape:
        raise ValueError('bootstrap matrices must be 2-D with identical shape')
    if A.shape[1] != pa.size:
        raise ValueError('bootstrap matrices must have m columns matching the point vectors')

    m = pa.size
    keep = np.isfinite(pa) & np.isfinite(pb)
    diff = pa[keep] - pb[keep]

    row_ok = np.isfinite(A).any(axis=1) & np.isfinite(B).any(axis=1)
    if not np.any(row_ok) or not np.any(keep):
        return diff, np.full(diff.shape, np.nan), np.full(diff.shape, np.nan), 0

    nb = int(np.count_nonzero(row_ok))
    D = A[np.ix_(row_ok, keep)] - B[np.ix_(row_ok, keep)]
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        lo, hi = np.nanpercentile(D, [2.5, 97.5], axis=0, method='linear')
    return diff, np.asarray(lo, dtype=np.float64), np.asarray(hi, dtype=np.float64), nb
