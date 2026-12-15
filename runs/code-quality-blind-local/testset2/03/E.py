import numpy as np


def paired_diff(point_a, point_b, A, B):
    pa = np.asarray(point_a)
    pb = np.asarray(point_b)
    Am = np.asarray(A)
    Bm = np.asarray(B)

    if (pa.ndim != 1 or pb.ndim != 1 or pa.shape[0] != pb.shape[0]
            or Am.ndim != 2 or Bm.ndim != 2
            or Am.shape != Bm.shape
            or Am.shape[1] != pa.shape[0]):
        raise ValueError(
            "point_a and point_b must be equal-length 1-D vectors and "
            "A and B must be 2-D arrays of the same shape (nb, m) with "
            "m equal to the point vector length"
        )

    pa = pa.astype(float)
    pb = pb.astype(float)
    Am = Am.astype(float)
    Bm = Bm.astype(float)

    col_mask = np.isfinite(pa) & np.isfinite(pb)
    row_mask = np.isfinite(Am).any(axis=1) & np.isfinite(Bm).any(axis=1)
    rows = np.nonzero(row_mask)[0]
    cols = np.nonzero(col_mask)[0]

    diff = pa[col_mask] - pb[col_mask]

    if rows.size == 0 or cols.size == 0:
        nan = np.full(cols.size, np.nan, dtype=float)
        return diff, nan, nan.copy(), 0

    mat = Am[np.ix_(rows, cols)] - Bm[np.ix_(rows, cols)]

    lo = np.full(cols.size, np.nan, dtype=float)
    hi = np.full(cols.size, np.nan, dtype=float)
    for j in range(cols.size):
        col = mat[:, j]
        vals = col[np.isfinite(col)]
        if vals.size == 0:
            continue
        lo[j] = np.percentile(vals, 2.5, method='linear')
        hi[j] = np.percentile(vals, 97.5, method='linear')

    return diff, lo, hi, int(rows.size)
