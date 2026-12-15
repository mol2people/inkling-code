import numpy as np


def rcs_d2(x, knots):
    knots = np.asarray(knots, dtype=np.float64)
    k0, k1, c, d = knots
    denom = (d - k0) ** 2

    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 0:
        x = x.reshape(1)
    flat = x.ravel()

    out = np.full((flat.size, 2), np.nan, dtype=np.float64)
    finite = np.isfinite(flat)
    if not finite.any():
        return out

    fx = np.minimum(flat[finite], d)  # finite x clamped at d
    mask = (fx > k0) & (fx < d)  # outside [k0, d]: exact zeros

    cols = np.zeros((fx.size, 2), dtype=np.float64)
    for j, u in enumerate((k0, k1)):
        pos = (d - u) / (d - c)
        neg = (c - u) / (d - c)
        num = (np.maximum(fx - u, 0.0)
               - pos * np.maximum(fx - c, 0.0)
               + neg * np.maximum(fx - d, 0.0))
        cols[:, j] = np.where(mask, 6.0 * num / denom, 0.0)

    out[finite] = cols
    return out
