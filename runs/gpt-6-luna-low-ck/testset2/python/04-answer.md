<!-- profile=gpt-6-luna-low-ck qid=4 ts=2026-12-15T13:31:42+01:00 -->
<!-- answer -->
import numpy as np

def rcs_d2(x, knots):
    x = np.asarray(x, dtype=np.float64)
    knots = np.asarray(knots, dtype=np.float64)
    u0, u1, c, d = knots
    out = np.zeros((x.size, 2), dtype=np.float64)
    finite = np.isfinite(x)
    active = finite & (x > knots[0]) & (x < d)
    if np.any(active):
        xx = x[active]
        for j, u in enumerate((u0, u1)):
            bracket = np.maximum(xx - u, 0.0) - ((d - u) / (d - c)) * np.maximum(xx - c, 0.0) + ((c - u) / (d - c)) * np.maximum(xx - d, 0.0)
            out[active, j] = 6.0 * bracket / (d - knots[0]) ** 2
    out[~finite, :] = np.nan
    return out
