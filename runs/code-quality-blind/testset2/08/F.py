import numpy as np

def adjust_pvalues(p):
    p = np.asarray(p, dtype=float)
    bh = np.full(p.shape, np.nan)
    holm = np.full(p.shape, np.nan)
    flat = p.reshape(-1)
    fin = np.flatnonzero(np.isfinite(flat))
    m = fin.size
    if m == 0:
        return bh, holm
    v = np.clip(flat[fin], 0.0, 1.0)
    o = np.argsort(v, kind='stable')
    s = v[o]
    r = np.arange(1, m + 1, dtype=float)
    b = np.minimum(np.minimum.accumulate((m * s / r)[::-1])[::-1], 1.0)
    h = np.minimum(np.maximum.accumulate((m - r + 1) * s), 1.0)
    bf = np.full(flat.shape, np.nan)
    hf = np.full(flat.shape, np.nan)
    bf[fin[o]] = b
    hf[fin[o]] = h
    return bf.reshape(p.shape), hf.reshape(p.shape)