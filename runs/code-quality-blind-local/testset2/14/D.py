import numpy as np

def peak_refine(P, periods, freqs):
    P = np.asarray(P, dtype=float)
    periods = np.asarray(periods, dtype=float)
    freqs = np.asarray(freqs, dtype=float)
    n = P.shape[0]
    i = int(np.argmax(P))
    if i == 0 or i == n - 1:
        return float(periods[i])
    x = freqs[i - 1:i + 2]
    y = P[i - 1:i + 2]
    A = np.column_stack([x * x, x, np.ones_like(x)])
    try:
        a, b, c = np.linalg.solve(A, y)
    except np.linalg.LinAlgError:
        return float(periods[i])
    if not np.isfinite(a) or a >= 0.0:
        return float(periods[i])
    xv = -b / (2.0 * a)
    if not np.isfinite(xv):
        return float(periods[i])
    lo = min(x[0], x[1], x[2])
    hi = max(x[0], x[1], x[2])
    if xv < lo or xv > hi:
        return float(periods[i])
    return float(1.0 / xv)
