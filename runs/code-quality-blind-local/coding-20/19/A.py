import numpy as np


def bands(point, a, b):
    """Simultaneous bootstrap bands for a length-m point contrast.

    point : (m,) point estimates.
    a, b  : aligned (B, m) bootstrap matrices, B >= 2.

    Returns (lower, upper): point +/- multiplier * column SD of the
    a - b differences, where the multiplier is the type-7 95th percentile
    of the row maxima of |difference - point| / column SD. Excluded
    columns (non-finite point estimate) get NaN; if no columns survive or
    fewer than two rows survive, both vectors are all-NaN.
    """
    point = np.asarray(point, dtype=float)
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    m = point.shape[0]

    # Retain columns with finite point estimates
    col_mask = np.isfinite(point)
    if not np.any(col_mask):
        return np.full(m, np.nan), np.full(m, np.nan)

    # Keep only rows with finite a - b on every retained column
    D = a - b
    row_mask = np.all(np.isfinite(D[:, col_mask]), axis=1)
    Ds = D[np.ix_(row_mask, col_mask)]

    if Ds.shape[0] < 2 or Ds.shape[1] == 0:
        return np.full(m, np.nan), np.full(m, np.nan)

    # Column SDs (ddof=1) of the surviving differences
    sd = Ds.std(axis=0, ddof=1)

    # Common multiplier: type-7 95th percentile of row maxima of |dev|/sd
    dev = np.abs(Ds - point[col_mask]) / sd
    rowmax = dev.max(axis=1)
    mult = np.percentile(rowmax, 95)  # NumPy default is type-7 (linear)

    lower = np.full(m, np.nan)
    upper = np.full(m, np.nan)
    lower[col_mask] = point[col_mask] - mult * sd
    upper[col_mask] = point[col_mask] + mult * sd
    return lower, upper
