import numpy as np


def peak_refine(P, periods, freqs):
    P = np.asarray(P, dtype=np.float64)
    periods = np.asarray(periods, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)
    i = int(np.argmax(P))
    k = P.size
    if i == 0 or i == k - 1:
        return float(periods[i])
    x = freqs[i - 1:i + 2]
    y = P[i - 1:i + 2]
    center = float(x[1])
    a, b, _ = np.polyfit(x - center, y, 2)
    if not (np.isfinite(a) and np.isfinite(b)) or a >= 0.0:
        return float(periods[i])
    x_star = center - float(b) / (2.0 * float(a))
    if not np.isfinite(x_star) or not (x.min() <= x_star <= x.max()):
        return float(periods[i])
    return float(1.0 / x_star)
