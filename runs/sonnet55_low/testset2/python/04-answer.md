<!-- profile=sonnet55_low qid=4 wall=10 completion_tokens=600 rounds=1 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:39:24Z -->

<!-- tool transcript (not submitted) -->
Algebra: for c<=x<=d the bracket equals (c-u)(d-x)/(d-c) (cancellation-free, exactly 0 at x=d after clamp); for x<c only max(x-u,0) survives. Clamp x to d; non-finite x gives NaN in both columns. Compared with mpmath 50-digit evaluation of the original formula at knots, interior, near-d, 1e300 points (match ~1e-14, exact zeros outside); empty/singleton/scalar shapes ok.

<!-- answer -->
import numpy as np

def rcs_d2(x, knots):
    x = np.asarray(x, dtype=float).ravel()
    k0, k1, c, d = (float(k) for k in knots)
    out = np.full((x.shape[0], 2), np.nan)
    ok = np.isfinite(x)
    xc = np.minimum(x[ok], d)                       # clamp: x >= d gives exact zeros
    den = (d - k0) ** 2
    tail = (d - xc) / (d - c)                       # on [c, d] the bracket collapses to (c-u)(d-x)/(d-c)
    for j, u in enumerate((k0, k1)):
        below = np.maximum(xc - u, 0.0)             # x < c: only the first term is active
        mid = (c - u) * tail
        out[ok, j] = 6.0 * np.where(xc < c, below, mid) / den
    return out
