<!-- profile=gemma4-26b-a4b-ck qid=4 ts=2026-12-16T00:00:00Z -->
<!-- answer -->
import numpy as np

def rcs_d2(x, knots):
    if len(x) == 0:
        return np.zeros((0, 2))
    x = np.atleast_1d(x).astype(float)
    n = len(x)
    res = np.zeros((n, 2))
    non_finite = ~np.isfinite(x)
    res[non_finite, :] = np.nan
    for j in range(2):
        u_j = knots[j]
        c_j = knots[2]
        d_j = knots[3]
        k0 = knots[0]
        mask = (x > k0) & (x < d_j)
        if not np.any(mask):
            continue
        x_v = x[mask]
        t1 = np.maximum(x_v - u_j, 0)
        t2 = ((d_j - u_j) / (d_j - c_j)) * np.maximum(x_v - c_j, 0)
        t3 = ((c_j - u_j) / (d_j - c_j)) * np.maximum(x_v - d_j, 0)
        bracket = t1 - t2 + t3
        res[mask, j] = 6 * bracket / (d_j - k0)**2
    return res
