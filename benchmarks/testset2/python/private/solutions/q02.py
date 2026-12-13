import numpy as np


def ar1_profile(y, t, phi):
    y = np.asarray(y, dtype=np.float64)
    t = np.asarray(t, dtype=np.float64)
    n = y.size
    phi = float(phi)
    m = float(np.max(np.abs(y)))
    if m == 0.0:
        return -np.inf
    u = y / m
    if n > 1:
        gap = np.diff(t)
        if phi > 0.0:
            lg = gap * np.log(phi)
            q = np.exp(lg)
            one_minus_q2 = -np.expm1(2.0 * lg)
            s = u[0] ** 2 + np.sum((u[1:] - q * u[:-1]) ** 2 / one_minus_q2)
            logdet = np.sum(np.log(one_minus_q2))
        else:
            s = u[0] ** 2 + np.sum(u[1:] ** 2)
            logdet = 0.0
    else:
        s = u[0] ** 2
        logdet = 0.0
    return float(n * (np.log(s / n) + 2.0 * np.log(m)) + logdet)
