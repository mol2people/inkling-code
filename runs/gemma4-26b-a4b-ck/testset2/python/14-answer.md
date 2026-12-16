<!-- profile=gemma4-26b-a4b-ck qid=14 ts=2026-12-16T00:50:14+0100 -->
<!-- answer -->
import numpy as np


def peak_refine(P, periods, freqs):
    """Refine the first maximum of P by a parabola through its neighboring frequency-P points.
    The routine runs in O(n) time to find the maximum and uses O(1) additional space.
    It returns periods[i] whenever the parabola is not strictly concave or its finite vertex lies outside the three-point frequency interval.
    """
    P_arr = np.asarray(P, dtype=np.float64)
    periods_arr = np.asarray(periods, dtype=np.float64)
    freqs_arr = np.asarray(freqs, dtype=np.float64)
    n = P_arr.shape[0]
    i = int(np.argmax(P_arr))
    if i == 0 or i == n - 1:
        return float(periods_arr[i])
    x0, x1, x2 = freqs_arr[i - 1], freqs_arr[i], freqs_arr[i + 1]
    y0, y1, y2 = P_arr[i - 1], P_arr[i], P_arr[i + 1]
    slope_left = (y1 - y0) / (x1 - x0)
    slope_right = (y2 - y1) / (x2 - x1)
    a = (slope_right - slope_left) / (x2 - x0)
    if not np.isfinite(a) or a >= 0.0:
        return float(periods_arr[i])
    dx0 = x0 - x1
    b = (y0 - y1 - a * dx0 * dx0) / dx0
    dx_v = -b / (2.0 * a)
    x_v = x1 + dx_v
    lo = min(x0, x1, x2)
    hi = max(x0, x1, x2)
    if not np.isfinite(x_v) or x_v < lo or x_v > hi:
        return float(periods_arr[i])
    return float(1.0 / x_v)
