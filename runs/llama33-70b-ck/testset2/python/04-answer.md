<!-- profile=llama33-70b-ck qid=4 ts=2026-12-16T00:34:25+01:00 -->
<!-- answer -->
import numpy as np


def rcs_d2(x, knots):
    x_arr = np.asarray(x, dtype=np.float64)
    if x_arr.ndim == 0:
        x_arr = x_arr.reshape(1)
    k0, k1, c, d = (float(v) for v in knots)
    scale = 6.0 / ((d - k0) ** 2)
    finite = np.isfinite(x_arr)
    xc = np.where(finite, np.clip(x_arr, k0, d), d)

    def col(u):
        a = np.maximum(xc - u, 0.0)
        b = np.maximum(xc - c, 0.0)
        e = np.maximum(xc - d, 0.0)
        return scale * (a - (d - u) / (d - c) * b + (c - u) / (d - c) * e)

    out = np.column_stack((col(k0), col(k1))).astype(np.float64, copy=False)
    out[~finite, :] = np.nan
    zero_mask = finite & ((x_arr <= k0) | (x_arr >= d))
    out[zero_mask, :] = 0.0
    return out
