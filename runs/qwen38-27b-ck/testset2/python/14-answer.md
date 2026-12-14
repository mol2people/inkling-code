<!-- profile=qwen38-27b-ck qid=14 wall=300 completion_tokens=1600 rounds=2 execs=3 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T16:00:00+00:00 -->

<!-- tool transcript (not submitted) -->
```
i = argmax (first max). If i is first/last, return periods[i]. Otherwise
fit the parabola through (freqs[i-1],P[i-1]), (freqs[i],P[i]),
(freqs[i+1],P[i+1]) in closed form, centered at g = f - freqs[i] so no
Vandermonde conditioning issues for large frequencies: C = P[i], and
from the two remaining equations with det = g0*g2*(g0-g2),
A = ((y0-y1)*g2 - (y2-y1)*g0)/det, B = (g0^2*(y2-y1) - g2^2*(y0-y1))/det
(A is the quadratic coefficient, shift-invariant). Fallback to
periods[i] if det is zero/non-finite (duplicate freqs), if A or B is
non-finite, if A >= 0, or if the vertex fv = f1 - B/(2A) lies outside
the closed interval [min,freqs[i-1..i+1],max]. Otherwise return 1/fv
(inf if fv == 0, without a divide-by-zero warning). Verified vs a
np.polyfit reference on 400 random cases (worst relerr 1.2e-12, incl.
increasing/decreasing/exponential grids), plus edge cases: peak at
first/last index, n=1, n=2, symmetric peak (exact 5.0), tied max (first
index wins), flat spectrum, huge frequencies (1e9; my answer 1.7e-9
closer to truth than polyfit). Inputs only read.
```

<!-- answer -->
import numpy as np


def peak_refine(P, periods, freqs):
    """Refine the spectral period at the highest peak via a parabola fit.

    i is the first index attaining the maximum of P. If i is the first or
    last index, return periods[i]. Otherwise fit the unique parabola
    through the three points (freqs[i-1:i+2], P[i-1:i+2]) with frequency as
    abscissa. If the leading (quadratic) coefficient is non-finite or
    nonnegative, or the vertex lies outside the closed interval spanned by
    the three frequencies, return periods[i] unchanged; otherwise return
    the reciprocal of the vertex frequency. The fit is done in closed form
    centered at the peak frequency, which is exact and stable for any
    monotone frequency grid. Inputs are preserved.
    """
    P = np.asarray(P, dtype=np.float64)
    periods = np.asarray(periods, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)
    n = P.size
    i = int(np.argmax(P))
    if i == 0 or i == n - 1:
        return float(periods[i])
    f0, f1, f2 = freqs[i - 1], freqs[i], freqs[i + 1]
    y0, y1, y2 = P[i - 1], P[i], P[i + 1]
    g0 = f0 - f1
    g2 = f2 - f1
    det = g0 * g2 * (g0 - g2)
    if det == 0.0 or not np.isfinite(det):
        return float(periods[i])
    dy0 = y0 - y1
    dy2 = y2 - y1
    A = (dy0 * g2 - dy2 * g0) / det
    B = (g0 * g0 * dy2 - g2 * g2 * dy0) / det
    if not (np.isfinite(A) and np.isfinite(B)) or A >= 0.0:
        return float(periods[i])
    fv = f1 - B / (2.0 * A)
    lo = f1 + min(g0, g2)
    hi = f1 + max(g0, g2)
    if not (lo <= fv <= hi):
        return float(periods[i])
    if fv == 0.0:
        return float('inf')
    return float(1.0 / fv)
