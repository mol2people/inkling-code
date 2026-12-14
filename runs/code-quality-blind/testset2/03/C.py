import numpy as np

def paired_diff(point_a, point_b, A, B):
    """Paired bootstrap draw intervals for two point vectors.

    Keeps columns where both point values are finite (diff = point_a -
    point_b there) and rows with at least one finite value in A and at least
    one finite value in B. Returns (diff, lo, hi, nb) where lo/hi are the
    type-7 (linear) 2.5% and 97.5% percentiles down each column of A - B over
    kept rows, ignoring NaN; if no row or no column survives, nb is 0 and the
    bounds are NaN with the same length as diff. No warning is emitted for
    all-NaN columns.
    """
    pa = np.asarray(point_a, dtype=np.float64)
    pb = np.asarray(point_b, dtype=np.float64)
    Am = np.asarray(A, dtype=np.float64)
    Bm = np.asarray(B, dtype=np.float64)

    if pa.ndim != 1 or pb.ndim != 1 or pa.shape[0] != pb.shape[0]:
        raise ValueError("point vectors must be 1-D and of equal length")
    m = pa.shape[0]
    if Am.ndim != 2 or Bm.ndim != 2 or Am.shape != Bm.shape or Am.shape[1] != m:
        raise ValueError("matrices must be 2-D with shape (nb, m)")

    kept_cols = np.where(np.isfinite(pa) & np.isfinite(pb))[0]
    diff = pa[kept_cols] - pb[kept_cols]
    nc = kept_cols.size

    kept_rows = np.where(np.isfinite(Am).any(axis=1) & np.isfinite(Bm).any(axis=1))[0]
    nr = kept_rows.size

    if nc == 0 or nr == 0:
        return diff, np.full(nc, np.nan), np.full(nc, np.nan), 0

    D = Am[kept_rows][:, kept_cols] - Bm[kept_rows][:, kept_cols]
    all_nan = ~np.isfinite(D).any(axis=0)
    Dsafe = np.where(all_nan[None, :], 0.0, D)
    lo = np.nanpercentile(Dsafe, 2.5, axis=0)
    hi = np.nanpercentile(Dsafe, 97.5, axis=0)
    lo[all_nan] = np.nan
    hi[all_nan] = np.nan
    return diff, lo, hi, int(nr)