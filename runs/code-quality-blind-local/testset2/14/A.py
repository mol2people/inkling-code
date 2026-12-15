import numpy as np


def peak_refine(P, periods, freqs):
    P = np.asarray(P, dtype=np.float64)
    periods = np.asarray(periods, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)

    n = P.size
    i = int(np.argmax(P))
    if i == 0 or i == n - 1:
        return periods[i]

    x0, x1, x2 = freqs[i - 1], freqs[i], freqs[i + 1]
    p0, p1, p2 = P[i - 1], P[i], P[i + 1]
    h1 = x1 - x0
    h2 = x2 - x1
    if h1 == 0.0 or h2 == 0.0 or h1 + h2 == 0.0:
        return periods[i]

    s_left = (p1 - p0) / h1
    s_right = (p2 - p1) / h2
    a = (s_right - s_left) / (h1 + h2)
    if not np.isfinite(a) or a >= 0.0:
        return periods[i]

    b = s_left + a * h1
    xv = x1 - b / (2.0 * a)
    lo = x0 if x0 < x2 else x2
    hi = x2 if x0 < x2 else x0
    if not np.isfinite(xv) or xv < lo or xv > hi:
        return periods[i]

    return 1.0 / xv
