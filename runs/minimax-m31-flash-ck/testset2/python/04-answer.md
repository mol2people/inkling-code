<!-- profile=minimax-m31-flash-ck qid=4 ts=2026-12-16T00:52:49+01:00 -->
<!-- answer -->
import numpy as np


def rcs_d2(x, knots):
    """Second derivatives of the two restricted cubic spline basis columns.

    For j = 0, 1 the column is 6 * (max(x-u, 0) - (d-u)/(d-c) max(x-c, 0) +
    (c-u)/(d-c) max(x-d, 0)) / (d-knots[0])^2 with u = knots[j], c = knots[2],
    d = knots[3].  Finite x are clamped to at most d and the result is exactly
    zero for x <= knots[0] and x >= d; NaN and infinite x give NaN.

    Vectorised: O(n) time and memory.  The exact zeros are produced by
    masking the interior region rather than by relying on cancellation.
    """
    x = np.atleast_1d(np.asarray(x, dtype=np.float64))
    knots = np.asarray(knots, dtype=np.float64)
    u0 = knots[0]
    c = knots[2]
    d = knots[3]
    denom = (d - u0) ** 2

    out = np.full((x.size, 2), np.nan, dtype=np.float64)
    finite = np.isfinite(x)
    if not np.any(finite):
        return out

    xf = np.minimum(x[finite], d)
    inner = (xf > u0) & (xf < d)
    cols = np.zeros((2, xf.size), dtype=np.float64)
    if np.any(inner):
        xi = xf[inner]
        for j in range(2):
            u = knots[j]
            bracket = (np.maximum(xi - u, 0.0)
                       - (d - u) / (d - c) * np.maximum(xi - c, 0.0)
                       + (c - u) / (d - c) * np.maximum(xi - d, 0.0))
            cols[j, inner] = 6.0 * bracket / denom
    out[finite, :] = cols.T
    return out
