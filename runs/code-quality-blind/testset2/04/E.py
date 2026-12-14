import numpy as np

def rcs_d2(x, knots):
    """Analytic second derivative of the two restricted cubic spline basis
    columns for four strictly increasing knots.

    Column j (j=0,1) uses u=knots[j], c=knots[2], d=knots[3]:
    6/(d-knots[0])^2 * [max(x-u,0) - (d-u)/(d-c)*max(x-c,0) +
    (c-u)/(d-c)*max(x-d,0)] (the cubic h(z)=max(z,0)^3 has h''=6 max(z,0)).
    Finite x are clamped to at most d before evaluating, and the result is
    exactly 0 for x <= knots[0] and x >= d; NaN and infinities propagate as
    NaN. Returns an array of shape (len(x), 2).
    """
    x = np.asarray(x, dtype=np.float64).ravel()
    knots = np.asarray(knots, dtype=np.float64)
    n = x.size
    u0, u1, c, d = knots[0], knots[1], knots[2], knots[3]
    denom = (d - knots[0]) ** 2

    out = np.full((n, 2), np.nan)
    fin = np.isfinite(x)
    if fin.any():
        xf = x[fin]
        xv = np.minimum(xf, d)                       # clamp to at most d
        zero = (xf >= d) | (xf <= knots[0])
        for j, u in enumerate((u0, u1)):
            A = (d - u) / (d - c)
            B = (c - u) / (d - c)
            col = 6.0 / denom * (np.maximum(xv - u, 0.0)
                                 - A * np.maximum(xv - c, 0.0)
                                 + B * np.maximum(xv - d, 0.0))
            out[fin, j] = np.where(zero, 0.0, col)
    return out