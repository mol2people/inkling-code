<!-- profile=llama33-70b-ck qid=14 ts=2026-12-16T00:30:14+0100 -->
<!-- answer -->
import numpy as np


def peak_refine(P, periods, freqs):
    P = np.asarray(P, dtype=np.float64)
    periods = np.asarray(periods, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)
    n = P.size
    i = int(np.argmax(P))
    if i == 0 or i == n - 1:
        return float(periods[i])
    f3 = freqs[i - 1:i + 2]
    y3 = P[i - 1:i + 2]
    f0 = float(f3[1])
    x = f3 - f0
    A = np.column_stack((x * x, x, np.ones(3, dtype=np.float64)))
    try:
        coeff = np.linalg.solve(A, y3)
    except np.linalg.LinAlgError:
        return float(periods[i])
    a, b = float(coeff[0]), float(coeff[1])
    if not (np.isfinite(a) and np.isfinite(b)) or a >= 0.0:
        return float(periods[i])
    xv = -b / (2.0 * a)
    if not np.isfinite(xv):
        return float(periods[i])
    fv = f0 + xv
    lo = float(np.min(f3))
    hi = float(np.max(f3))
    if fv < lo or fv > hi:
        return float(periods[i])
    return float(1.0 / fv)
