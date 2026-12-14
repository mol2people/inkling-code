<!-- profile=sonnet55_low qid=14 wall=30 completion_tokens=900 rounds=2 execs=2 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:41:19Z -->

<!-- tool transcript (not submitted) -->
Parabola fitted in coordinates centred on the peak sample (a=(d1 x2-d2 x1)/det, b=(x1^2 d2-x2^2 d1)/det). First version had the determinant sign wrong (caught by comparing with np.polyfit on 2000 random cases, 696 mismatches); fixed, 0 mismatches including decreasing freqs, constant P (a=0 -> unchanged), edge peaks, n=1. Reciprocal computed under errstate ignore.

<!-- answer -->
import numpy as np

def peak_refine(P, periods, freqs):
    P = np.asarray(P, dtype=float)
    periods = np.asarray(periods, dtype=float)
    freqs = np.asarray(freqs, dtype=float)
    i = int(np.argmax(P))
    if i == 0 or i == P.shape[0] - 1:
        return float(periods[i])
    x1, x2 = freqs[i - 1] - freqs[i], freqs[i + 1] - freqs[i]      # centre on the peak sample
    d1, d2 = P[i - 1] - P[i], P[i + 1] - P[i]
    den = x1 * x2 * (x1 - x2)
    with np.errstate(all='ignore'):
        a = (d1 * x2 - d2 * x1) / den
        b = (d2 * x1 * x1 - d1 * x2 * x2) / den
        if not np.isfinite(a) or a >= 0:
            return float(periods[i])
        vertex = freqs[i] - b / (2.0 * a)
        lo, hi = min(freqs[i - 1], freqs[i + 1]), max(freqs[i - 1], freqs[i + 1])
        if not np.isfinite(vertex) or vertex < lo or vertex > hi:
            return float(periods[i])
        return float(1.0 / vertex)
