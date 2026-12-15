import numpy as np


def _q7(v, p):
    # type-7 quantile (R default / NumPy 'linear'): for sorted finite v,
    # h = (n-1)*p, result = v[floor h] + (h - floor h) * (v[floor h + 1] - v[floor h])
    v = np.sort(v)
    n = v.size
    h = (n - 1) * p
    lo = int(np.floor(h))
    hi = min(lo + 1, n - 1)
    return v[lo] + (h - lo) * (v[hi] - v[lo])


def paired_diff(point_a, point_b, A, B):
    a = np.asarray(point_a, dtype=np.float64)
    b = np.asarray(point_b, dtype=np.float64)
    Am = np.asarray(A, dtype=np.float64)
    Bm = np.asarray(B, dtype=np.float64)
    if a.ndim != 1 or b.ndim != 1 or a.shape != b.shape:
        raise ValueError("point vectors must be 1-D and equal-length")
    if Am.ndim != 2 or Bm.ndim != 2 or Am.shape != Bm.shape:
        raise ValueError("matrices must be 2-D with identical shape")
    if Am.shape[1] != a.shape[0]:
        raise ValueError("matrix column count must match point vector length")

    col = np.isfinite(a) & np.isfinite(b)
    diff = a[col] - b[col]
    ncol = int(col.sum())
    row = np.isfinite(Am).any(axis=1) & np.isfinite(Bm).any(axis=1)
    nb = int(row.sum())

    if ncol == 0:
        empty = np.empty(0, dtype=np.float64)
        return diff, empty, empty, 0

    D = Am[row][:, col] - Bm[row][:, col]
    lo = np.empty(ncol, dtype=np.float64)
    hi = np.empty(ncol, dtype=np.float64)
    for j in range(ncol):
        v = D[:, j]
        v = v[np.isfinite(v)]
        if v.size == 0:
            lo[j] = hi[j] = np.nan
        else:
            lo[j] = _q7(v, 0.025)
            hi[j] = _q7(v, 0.975)
    return diff, lo, hi, nb
