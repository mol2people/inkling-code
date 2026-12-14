import numpy as np


def ar1_profile(y, t, phi):
    """Profile negative log likelihood of a zero-mean stationary AR(1).

    Complexity: O(n) time and O(n) memory. Scaling y by max|y| keeps squares finite
    across 1e-200..1e200, and expm1/log1p give accurate 1 - phi^(2*gap) near phi = 1.
    """
    y = np.asarray(y, dtype=np.float64)
    t = np.asarray(t, dtype=np.float64)
    phi = float(phi)
    n = y.size
    scale = np.max(np.abs(y))
    if scale == 0.0:
        return -np.inf
    ys = y / scale
    if n > 1:
        gaps = np.diff(t)
        if phi == 0.0:
            q = np.zeros(n - 1, dtype=np.float64)
            omq2 = np.ones(n - 1, dtype=np.float64)
        else:
            z = gaps * np.log1p(phi - 1.0)
            q = np.exp(z)
            omq2 = (-np.expm1(z)) * (1.0 + q)
        resid = ys[1:] - q * ys[:-1]
        S = ys[0] * ys[0] + np.sum(resid * resid / omq2)
        logterms = float(np.sum(np.log(omq2)))
    else:
        S = ys[0] * ys[0]
        logterms = 0.0
    return float(n * np.log(S / n) + logterms + 2.0 * n * np.log(scale))