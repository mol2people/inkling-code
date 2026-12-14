import numpy as np

def bands(point, a, b):
    """Simultaneous bootstrap bands for a length-m point contrast.

    Keeps columns with finite point and rows with finite a-b on all kept
    columns; returns two all-NaN vectors if <2 rows or no columns survive.
    Otherwise the common multiplier is the type-7 95th percentile (numpy
    linear) of the per-row maxima of |a-b-point|/SD over kept columns, with
    SD the ddof=1 column standard deviation of the surviving differences.
    """
    point = np.asarray(point, dtype=np.float64)
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    m = point.size
    d = a - b

    J = np.where(np.isfinite(point))[0]
    if J.size == 0:
        nv = np.full(m, np.nan)
        return nv.copy(), nv.copy()

    row_ok = np.all(np.isfinite(d[:, J]), axis=1)
    I = np.where(row_ok)[0]
    if I.size < 2:
        nv = np.full(m, np.nan)
        return nv.copy(), nv.copy()

    dsub = d[I][:, J]
    sd = np.std(dsub, axis=0, ddof=1)
    scaled = np.abs(dsub - point[J][None, :]) / sd[None, :]
    rmax = scaled.max(axis=1)
    mult = np.percentile(rmax, 95.0)   # type 7 (linear interpolation)

    lower = np.full(m, np.nan)
    upper = np.full(m, np.nan)
    lower[J] = point[J] - mult * sd
    upper[J] = point[J] + mult * sd
    return lower, upper