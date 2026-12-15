import numpy as np

def peak_refine(P, periods, freqs):
    P = np.asarray(P, dtype=np.float64)
    periods = np.asarray(periods, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)

    n = P.shape[0]
    maxv = np.max(P)
    i = int(np.nonzero(P == maxv)[0][0])  # first index attaining the maximum

    if i == 0 or i == n - 1:
        return periods[i]

    x0, x1, x2 = freqs[i - 1], freqs[i], freqs[i + 1]
    y0, y1, y2 = P[i - 1], P[i], P[i + 1]

    h0 = x1 - x0
    h1 = x2 - x1
    m01 = (y1 - y0) / h0
    m12 = (y2 - y1) / h1
    a = (m12 - m01) / (x2 - x0)

    if not np.isfinite(a) or a >= 0:
        return periods[i]

    b = m01 - a * (x0 + x1)
    vertex = -b / (2.0 * a)

    if not np.isfinite(vertex) or vertex < x0 or vertex > x2:
        return periods[i]

    return 1.0 / vertex
