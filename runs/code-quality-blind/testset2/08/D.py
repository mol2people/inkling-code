import numpy as np


def adjust_pvalues(p):
    """Return Benjamini-Hochberg and Holm adjusted p-values as float64 arrays.

    Complexity: O(m log m) time and O(m) memory for the m finite entries.
    Non-finite entries stay NaN, ties get equal values, and non-contiguous inputs work.
    """
    p = np.asarray(p, dtype=np.float64)
    bh_out = np.full(p.shape, np.nan, dtype=np.float64)
    holm_out = np.full(p.shape, np.nan, dtype=np.float64)
    if p.size == 0:
        return bh_out, holm_out
    pflat = p.ravel(order="C")
    finite = np.isfinite(pflat)
    m = int(np.count_nonzero(finite))
    if m == 0:
        return bh_out, holm_out
    pv = np.clip(pflat[finite], 0.0, 1.0)
    order = np.argsort(pv, kind="stable")
    sp = pv[order]
    ranks = np.arange(1, m + 1, dtype=np.float64)
    bh_sorted = np.minimum.accumulate((m * sp / ranks)[::-1])[::-1]
    bh_sorted = np.minimum(bh_sorted, 1.0)
    holm_sorted = np.minimum(
        np.maximum.accumulate((m - ranks + 1.0) * sp), 1.0
    )
    bh_vals = np.empty(m, dtype=np.float64)
    holm_vals = np.empty(m, dtype=np.float64)
    bh_vals[order] = bh_sorted
    holm_vals[order] = holm_sorted
    bflat = bh_out.ravel(order="C")
    hflat = holm_out.ravel(order="C")
    bflat[finite] = bh_vals
    hflat[finite] = holm_vals
    return bh_out, holm_out