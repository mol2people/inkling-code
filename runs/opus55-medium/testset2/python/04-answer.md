<!-- profile=opus55-medium qid=4 wall=29 completion_tokens=2500 rounds=4 execs=2 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:47:33Z -->

<!-- tool transcript (not submitted) -->
Clamp finite x to <= d; non-finite -> NaN rows. First version evaluated the bracket literally; Fraction reference showed relative error ~1e-9 just below d from cancellation. Replaced by the algebraically exact piecewise form: 0 below u, x-u on [u,c), (c-u)(d-x)/(d-c) on [c,d), 0 at/after d (rows with clamped x>=d set to exactly 0). Verified vs exact Fraction evaluation on 2006 points incl. nextafter at knots: worst rel err 3e-16, exact zeros outside [k0,d). Tested NaN/+-inf, +-1e300, empty, singleton, scalar.

<!-- answer -->
import numpy as np

def rcs_d2(x, knots):
    x = np.asarray(x, dtype=float).reshape(-1)
    k = np.asarray(knots, dtype=float)
    c, d = k[2], k[3]
    fin = np.isfinite(x)
    xc = np.minimum(np.where(fin, x, d), d)
    out = np.zeros((x.size, 2))
    s = 6.0 / (d - k[0]) ** 2
    for j in range(2):
        u = k[j]
        # exact simplification of the bracket on each interval:
        # [u,c): x-u ; [c,d): (c-u)(d-x)/(d-c) ; otherwise 0
        v = np.where(xc < c, np.maximum(xc - u, 0.0), (c - u) * (d - xc) / (d - c))
        out[:, j] = s * v
    out[xc >= d] = 0.0
    out[~fin] = np.nan
    return out
