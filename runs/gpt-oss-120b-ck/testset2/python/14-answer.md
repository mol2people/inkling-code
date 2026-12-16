<!-- profile=gpt-oss-120b-ck qid=14 ts=2026-12-16T15:19:00 -->
<!-- answer -->
import numpy as np

def peak_refine(P: np.ndarray, periods: np.ndarray, freqs: np.ndarray):
    """Refine period at highest spectral peak using a parabola.
    Returns refined period or original period at peak.
    """
    P = np.asarray(P, dtype=np.float64)
    periods = np.asarray(periods, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)
    i = int(np.argmax(P))
    if i == 0 or i == P.size - 1:
        return periods[i]
    x = freqs[i - 1:i + 2]
    y = P[i - 1:i + 2]
    # fit parabola y = a x^2 + b x + c
    coeffs = np.polyfit(x, y, 2)
    a, b, _ = coeffs
    if not np.isfinite(a) or a >= 0:
        return periods[i]
    vertex = -b / (2 * a)
    if vertex < x.min() or vertex > x.max():
        return periods[i]
    return 1.0 / vertex
