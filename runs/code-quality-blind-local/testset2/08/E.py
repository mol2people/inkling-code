import numpy as np


def adjust_pvalues(p):
    arr = np.array(p, dtype=np.float64)
    flat = arr.reshape(-1)
    mask = np.isfinite(flat)
    m = int(mask.sum())
    bh = np.full(arr.shape, np.nan, dtype=np.float64)
    holm = np.full(arr.shape, np.nan, dtype=np.float64)
    if m == 0:
        return bh, holm
    pf = np.clip(flat[mask], 0.0, 1.0)
    order = np.argsort(pf, kind='stable')
    sp = pf[order]
    ranks = np.arange(1, m + 1, dtype=np.float64)

    terms = (m * sp) / ranks
    suffix_min = np.minimum.accumulate(terms[::-1])[::-1]
    bh_sorted = np.minimum(suffix_min, 1.0)

    terms_h = (m - ranks + 1.0) * sp
    prefix_max = np.maximum.accumulate(terms_h)
    holm_sorted = np.minimum(prefix_max, 1.0)

    finite_idx = np.nonzero(mask)[0]
    fh_bh = bh.reshape(-1)
    fh_holm = holm.reshape(-1)
    fh_bh[finite_idx[order]] = bh_sorted
    fh_holm[finite_idx[order]] = holm_sorted
    return bh, holm
