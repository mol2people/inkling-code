import numpy as np

def peak_refine(P, periods, freqs):
    """Return the refined period at the first highest peak.

    Time is O(n) to find the first maximum followed by O(1) refinement, with no input mutation.
    All arithmetic is in double precision; any degenerate or non-downward local fit leaves periods[i] unchanged.
    """
    P = np.asarray(P, dtype=float)
    periods = np.asarray(periods, dtype=float)
    freqs = np.asarray(freqs, dtype=float)

    i = int(np.argmax(P))
    if i == 0 or i == P.shape[0] - 1:
        return float(periods[i])

    x0, x1, x2 = freqs[i - 1:i + 2]
    y0, y1, y2 = P[i - 1:i + 2]

    if x0 == x1 or x1 == x2 or x0 == x2:
        return float(periods[i])

    slope01 = (y1 - y0) / (x1 - x0)
    slope12 = (y2 - y1) / (x2 - x1)
    a = (slope12 - slope01) / (x2 - x0)

    if not np.isfinite(a) or a >= 0:
        return float(periods[i])

    b = slope01 - a * (x1 + x0)
    vertex = -b / (2.0 * a)

    if not np.isfinite(vertex):
        return float(periods[i])

    lo = min(x0, x1, x2)
    hi = max(x0, x1, x2)
    if vertex < lo or vertex > hi:
        return float(periods[i])

    with np.errstate(divide="ignore", invalid="ignore"):
        return float(1.0 / vertex)
