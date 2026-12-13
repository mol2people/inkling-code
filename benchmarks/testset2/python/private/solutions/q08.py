import numpy as np


def adjust_pvalues(p):
    p = np.asarray(p, dtype=np.float64)
    p_bh = np.full(p.shape, np.nan, dtype=np.float64)
    p_holm = np.full(p.shape, np.nan, dtype=np.float64)
    ok = np.flatnonzero(np.isfinite(p))
    m = int(ok.size)
    if m == 0:
        return p_bh, p_holm
    pv = np.clip(p[ok], 0.0, 1.0)
    order = np.argsort(pv, kind="mergesort")
    ranked = pv[order]
    ranks = np.arange(1, m + 1, dtype=np.float64)
    bh_raw = np.minimum(1.0, ranked * float(m) / ranks)
    bh = np.minimum.accumulate(bh_raw[::-1])[::-1]
    holm_raw = np.minimum(1.0, ranked * (float(m) - ranks + 1.0))
    holm = np.maximum.accumulate(holm_raw)
    p_bh[ok[order]] = bh
    p_holm[ok[order]] = holm
    return p_bh, p_holm
