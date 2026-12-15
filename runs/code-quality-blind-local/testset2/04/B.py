import numpy as np


def rcs_d2(x, knots):
    """Return the analytic second derivative of the two restricted-cubic-spline basis terms.

    Finite x is clamped to knots[3] before evaluation. Non-finite x and x >= knots[3] evaluate exactly
    as zero (non-finite x propagates as NaN instead), with NaN and infinities mapped to NaN. The scan is O(len(x)) and uses double precision throughout.
    """
    x_arr = np.asarray(x, dtype=np.float64)
    if x_arr.ndim == 0:
        x_arr = x_arr.reshape(1)
    knots = np.asarray(knots, dtype=np.float64)

    k0 = knots[0]
    k1 = knots[1]
    c = knots[2]
    d = knots[3]
    span = d - k0

    out = np.full((x_arr.shape[0], 2), np.nan, dtype=np.float64)
    finite = np.isfinite(x_arr)
    if not finite.any():
        return out

    y = np.minimum(x_arr[finite], d)
    for j in range(2):
        u = (k0 if j == 0 else k1)
        a = (d - u) / (d - c)
        b = (c - u) / (d - c)
        vals = np.maximum(y - u, 0.0) - a * np.maximum(y - c, 0.0) + b * np.maximum(y - d, 0.0)
        col = 6.0 * vals / span / span
        col[y <= k0] = 0.0
        col[y >= d] = 0.0
        out[finite, j] = col

    return out
