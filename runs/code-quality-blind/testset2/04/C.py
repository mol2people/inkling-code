import numpy as np


def rcs_d2(x, knots):
    """Second derivative of the restricted cubic spline basis columns 0 and 1.

    Complexity: O(len(x)) time and O(len(x)) memory; inputs are preserved.
    Finite x is clamped to at most knots[3], and non-finite x yields NaN.
    """
    x = np.asarray(x, dtype=np.float64)
    k = np.asarray(knots, dtype=np.float64)
    xf = x.ravel()
    u0, c, d = k[0], k[2], k[3]
    denom = (d - u0) ** 2
    out = np.empty((xf.size, 2), dtype=np.float64)
    finite = np.isfinite(xf)
    xc = np.where(finite, np.minimum(xf, d), 0.0)
    for j in range(2):
        u = k[j]
        bracket = (
            np.maximum(xc - u, 0.0)
            - ((d - u) / (d - c)) * np.maximum(xc - c, 0.0)
            + ((c - u) / (d - c)) * np.maximum(xc - d, 0.0)
        )
        val = 6.0 * bracket / denom
        val = np.where(finite, val, np.nan)
        val = np.where(finite & ((xf <= u0) | (xf >= d)), 0.0, val)
        out[:, j] = val
    return out