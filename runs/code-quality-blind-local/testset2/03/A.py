import numpy as np


def paired_diff(point_a, point_b, A, B):
    """Paired-diff intervals for two bootstrap matrices.

    Parameters
    ----------
    point_a, point_b : 1-D array-like, equal length m
    A, B : 2-D array-like, shape (nb, m)

    Returns
    -------
    (lower, upper, n_kept_rows)
      lower, upper : float arrays of length = number of kept point columns,
        the type-7 2.5% and 97.5% percentiles down each column of A - B over
        kept rows (NaN ignored; NaN where no finite values remain or no row
        or column survives)
      n_kept_rows : number of matrix rows that contained at least one finite
        value in A and at least one finite value in B (0 if none survive)
    """
    pa = np.asarray(point_a)
    pb = np.asarray(point_b)
    Af = np.asarray(A, dtype=np.float64)
    Bf = np.asarray(B, dtype=np.float64)

    if pa.ndim != 1 or pb.ndim != 1:
        raise ValueError("point vectors must be 1-D")
    if pa.shape[0] != pb.shape[0]:
        raise ValueError("point vectors must be equal length")
    m = pa.shape[0]
    if Af.ndim != 2 or Bf.ndim != 2:
        raise ValueError("A and B must be 2-D")
    if Af.shape != Bf.shape:
        raise ValueError("A and B must have identical shape")
    if Af.shape[1] != m:
        raise ValueError("matrix columns must equal the point length")

    paf = pa.astype(np.float64)
    pbf = pb.astype(np.float64)

    keep_cols = np.nonzero(np.isfinite(paf) & np.isfinite(pbf))[0]
    row_ok = np.isfinite(Af).any(axis=1) & np.isfinite(Bf).any(axis=1)
    kept_rows = np.nonzero(row_ok)[0]
    n_rows = kept_rows.size

    diff = paf[keep_cols] - pbf[keep_cols]
    n = diff.size
    lower = np.full(n, np.nan, dtype=np.float64)
    upper = np.full(n, np.nan, dtype=np.float64)

    if n_rows == 0 or n == 0:
        return lower, upper, 0

    dc = Af[np.ix_(kept_rows, keep_cols)] - Bf[np.ix_(kept_rows, keep_cols)]

    for j in range(n):
        v = dc[:, j]
        fin = v[np.isfinite(v)]
        if fin.size == 0:
            continue
        s = np.sort(fin)
        n_vals = s.size

        def pct(q):
            if n_vals == 1:
                return s[0]
            pos = (n_vals - 1) * q
            lo = int(np.floor(pos))
            hi = int(np.ceil(pos))
            if lo == hi:
                return s[lo]
            w = pos - lo
            return s[lo] * (1.0 - w) + s[hi] * w

        lower[j] = pct(0.025)
        upper[j] = pct(0.975)

    return lower, upper, n_rows
