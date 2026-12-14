<!-- profile=dsv41-flash-ck qid=14 wall=175 completion_tokens=260 rounds=2 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:28:54Z -->

<!-- tool transcript (not submitted) -->
```
Read prompt. Found first argmax index; returned periods[i] at array edges. Otherwise fit the
parabola through (freqs[i-1:i+2], P[i-1:i+2]) using divided differences: a = (s12-s01)/(x2-x0),
b = s01 - a*(x0+x1), vertex = -b/(2a). Returned periods[i] for non-finite/nonnegative a,
vertex outside [min x, max x] (both increasing and decreasing freqs), or zero/non-finite
vertex; else 1/vertex. Tested exact parabola recovery, decreasing freqs, edge and singleton
cases, vertex-in/out cases, warnings-as-errors, and input preservation.
```

<!-- answer -->
import numpy as np


def peak_refine(P, periods, freqs):
    """Refined period at the highest spectral peak via a 3-point parabola vertex.

    Complexity: O(n) time and O(1) extra space; inputs are preserved.
    Returns periods[i] when the parabola is invalid or its vertex leaves the frequency span.
    """
    P = np.asarray(P, dtype=np.float64)
    periods = np.asarray(periods, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)
    n = P.size
    i = int(np.argmax(P))
    if i == 0 or i == n - 1:
        return float(periods[i])
    x0, x1, x2 = float(freqs[i - 1]), float(freqs[i]), float(freqs[i + 1])
    y0, y1, y2 = float(P[i - 1]), float(P[i]), float(P[i + 1])
    if x1 == x0 or x2 == x1 or x2 == x0:
        return float(periods[i])
    s01 = (y1 - y0) / (x1 - x0)
    s12 = (y2 - y1) / (x2 - x1)
    a = (s12 - s01) / (x2 - x0)
    if not np.isfinite(a) or a >= 0.0:
        return float(periods[i])
    b = s01 - a * (x0 + x1)
    xv = -b / (2.0 * a)
    lo = min(x0, x1, x2)
    hi = max(x0, x1, x2)
    if not np.isfinite(xv) or xv < lo or xv > hi or xv == 0.0:
        return float(periods[i])
    return float(1.0 / xv)
