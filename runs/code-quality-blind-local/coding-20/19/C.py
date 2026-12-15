import numpy as np


def bands(point, a, b):
    """Simultaneous bands for a length-m contrast.

    Parameters
    ----------
    point : (m,) array_like
        Finite-or-invalid contrast estimates.
    a : (B, m) array_like
        Bootstrap matrix for a (aligned with b).
    b : (B, m) array_like
        Bootstrap matrix for b, aligned with a.

    Returns
    -------
    (lo, hi) : (m,) numpy.ndarray, (m,) numpy.ndarray
        Two separate vectors, point +/- multiplier * sd (NaN where excluded).
    """
    point = np.asarray(point, dtype=float)
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)

    m = point.shape[0]
    nans = np.full(m, np.nan)

    retained_cols = np.flatnonzero(np.isfinite(point))
    if retained_cols.size == 0:
        return nans.copy(), nans.copy()

    diff = a - b

    # Keep rows whose difference is finite on every retained column.
    finite_row = np.all(np.isfinite(diff[:, retained_cols]), axis=1)
    keep_rows = np.flatnonzero(finite_row)
    if keep_rows.size < 2:
        return nans.copy(), nans.copy()

    d = diff[np.ix_(keep_rows, retained_cols)]
    sd = np.std(d, axis=0, ddof=1)

    P = point[retained_cols]
    row_maxima = np.max(np.abs(d - P[None, :]) / sd[None, :], axis=1)

    # Type-7 percentile (linear interpolation), common multiplier.
    multiplier = np.percentile(row_maxima, 95.0, method='linear')

    lo = nans.copy()
    hi = nans.copy()
    lo[retained_cols] = P - multiplier * sd
    hi[retained_cols] = P + multiplier * sd
    return lo, hi
