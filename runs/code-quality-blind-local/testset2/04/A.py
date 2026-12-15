import numpy as np

def rcs_d2(x, knots):
    """Second derivative of the restricted cubic spline basis.

    x: numeric array-like; knots: four strictly increasing finite knots.
    Returns an (len(x), 2) float array; column j is d2/dx2 of the basis built
    from u = knots[j], c = knots[2], d = knots[3].
    """
    k = np.asarray(knots, dtype=float)
    k0, k1, k2, k3 = k
    d, c = k3, k2
    xarr = np.asarray(x, dtype=float).ravel()
    finite = np.isfinite(xarr)
    xe = np.minimum(xarr, d)  # clamp finite x to at most d
    out = np.full((xarr.size, 2), np.nan)
    denom = d - k0
    for j in range(2):
        u = k[j]
        a = (d - u) / (d - c)
        b = (c - u) / (d - c)
        # second derivative of h(z)=max(z,0)^3 is 6*max(z,0)
        bracket = np.maximum(xe - u, 0.0) - a * np.maximum(xe - c, 0.0) + b * np.maximum(xe - d, 0.0)
        val = (6.0 * bracket / denom) / denom
        val = np.where(xarr >= d, 0.0, val)
        out[:, j] = np.where(finite, val, np.nan)
    return out
