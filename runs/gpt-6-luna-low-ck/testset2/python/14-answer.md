<!-- profile=gpt-6-luna-low-ck qid=14 ts=2026-12-15T13:31:42+01:00 -->
<!-- answer -->
import numpy as np

def peak_refine(P, periods, freqs):
    P = np.asarray(P, dtype=np.float64)
    periods = np.asarray(periods, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)
    i = int(np.argmax(P))
    if i == 0 or i == P.size - 1:
        return float(periods[i])
    x = freqs[i - 1:i + 2]
    y = P[i - 1:i + 2]
    a, b, _ = np.linalg.solve(np.column_stack((x * x, x, np.ones(3))), y)
    if not np.isfinite(a) or a >= 0:
        return float(periods[i])
    vertex = -b / (2.0 * a)
    if not np.isfinite(vertex) or vertex < np.min(x) or vertex > np.max(x):
        return float(periods[i])
    return float(1.0 / vertex)
