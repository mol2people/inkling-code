import numpy as np

def adjust_pvalues(p):
    p = np.asarray(p, dtype=float)
    bh = np.full(p.shape, np.nan)
    holm = np.full(p.shape, np.nan)
    finite = np.isfinite(p)
    m = int(finite.sum())
    if m == 0:
        return bh, holm
    v = np.clip(p[finite], 0.0, 1.0)
    order = np.argsort(v, kind='stable')
    s = v[order]
    r = np.arange(1, m + 1)
    b = np.minimum.accumulate((m * s / r)[::-1])[::-1]
    h = np.maximum.accumulate((m - r + 1) * s)
    bo = np.empty(m)
    ho = np.empty(m)
    bo[order] = np.minimum(b, 1.0)
    ho[order] = np.minimum(h, 1.0)
    bh[finite] = bo
    holm[finite] = ho
    return bh, holm