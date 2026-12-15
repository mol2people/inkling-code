import numpy as np

def rcs_d2(x, knots):
    """Analytic second derivative of the restricted cubic spline basis.

    Parameters
    ----------
    x : numeric array-like
        Abscissas (finite or arbitrary; NaN/inf propagate as NaN).
    knots : array-like
        Four strictly increasing finite knots [k0, k1, c, d].

    Returns
    -------
    (len(x), 2) ndarray
        Column j is 6/(d-k0)^2 * [max(x-u_j,0) - (d-u_j)/(d-c)*max(x-c,0)
                                  + (c-u_j)/(d-c)*max(x-d,0)]
        with u_0 = knots[0], u_1 = knots[1], c = knots[2], d = knots[3].
    """
    x = np.asarray(x, dtype=float)
    if x.ndim == 0:
        x = x.reshape(1)
    k = np.asarray(knots, dtype=float)
    a, u1, c, d = k[0], k[1], k[2], k[3]
    finite = np.isfinite(x)
    xd = np.minimum(x, d)  # clamp finite x to at most d
    scale = 6.0 / ((d - a) ** 2)
    out = np.full((x.size, 2), np.nan, dtype=float)
    if x.size == 0:
        return out
    hinge_c = np.maximum(xd - c, 0.0)
    hinge_d = np.maximum(xd - d, 0.0)
    for j, u in enumerate((a, u1)):
        hinge_u = np.maximum(xd - u, 0.0)
        num = hinge_u - ((d - u) / (d - c)) * hinge_c + ((c - u) / (d - c)) * hinge_d
        out[:, j] = scale * num
    out[~finite] = np.nan                       # propagate NaN and infinities as NaN
    zero = finite & ((x <= a) | (x >= d))       # exact zero outside [a, d)
    out[zero] = 0.0
    return out
