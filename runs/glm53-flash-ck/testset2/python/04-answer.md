<!-- profile=glm53-flash-ck qid=4 wall=300 completion_tokens=450 rounds=2 execs=4 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:22:14Z -->

<!-- tool transcript (not submitted) -->
Direct evaluation of 6*[max(x-u,0) - (d-u)/(d-c) max(x-c,0) + (c-u)/(d-c) max(x-d,0)]/(d-k0)^2 for u in {knots[0], knots[1]}, vectorized over x. Non-finite x are set to NaN, which propagates through maximum/minimum; finite x clamped with minimum(x, d) so the third hinge is identically zero, and an explicit where(x >= d, 0, .) makes columns exactly zero at and beyond d (including 1e300); x <= knots[0] gives exact zero hinges. Verified by central finite differences of the cubic basis at 8 points across all hinge regions (agreement 1e-4), exact-zero regions, NaN/inf propagation, empty and singleton inputs, run with warnings-as-errors.

<!-- answer -->
import numpy as np


def rcs_d2(x, knots):
    """Analytic second derivative (len(x), 2) of the restricted cubic spline
    basis built from u = knots[j] (j = 0, 1), c = knots[2], d = knots[3]:
    6*(max(x-u,0) - (d-u)/(d-c)*max(x-c,0) + (c-u)/(d-c)*max(x-d,0))/(d-k0)^2.
    Finite x are clamped to at most d before evaluation; NaN and infinities
    propagate to NaN; empty and singleton x supported."""
    xa = np.asarray(x, dtype=float).ravel()
    kk = np.asarray(knots, dtype=float).ravel()
    k0, k1, c, d = kk[0], kk[1], kk[2], kk[3]
    xf = np.where(np.isfinite(xa), xa, np.nan)
    xd = np.minimum(xf, d)                    # clamp finite x at d; NaN kept
    dc = d - c
    norm = (d - k0) ** 2
    out = np.empty((xa.size, 2), dtype=float)
    for j, u in enumerate((k0, k1)):
        t1 = np.maximum(xd - u, 0.0)
        t2 = (d - u) / dc * np.maximum(xd - c, 0.0)
        t3 = (c - u) / dc * np.maximum(xd - d, 0.0)
        col = 6.0 * (t1 - t2 + t3) / norm
        col = np.where(xd >= d, 0.0, col)     # exactly zero at and beyond d
        out[:, j] = col
    return out
