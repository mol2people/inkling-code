import numpy as np


def adjust_pvalues(p):
    """
    Return Benjamini-Hochberg and Holm adjusted p-values as float64 arrays
    with the same shape as the input.

    Non-finite entries are ignored (NaN in both outputs). Finite entries are
    clipped to [0, 1]. Complexity is O(m log m) for m finite entries plus O(m)
    scans. Finite arithmetic is done in double precision; no input is mutated.
    """
    arr = np.asarray(p, dtype=np.float64)
    shape = arr.shape
    flat = arr.reshape(-1)
    finite = np.isfinite(flat)
    out_bh = np.full(flat.shape, np.nan, dtype=np.float64)
    out_holm = np.full(flat.shape, np.nan, dtype=np.float64)
    m = int(finite.sum())
    if m == 0:
        return out_bh.reshape(shape), out_holm.reshape(shape)

    idx = np.flatnonzero(finite)
    vals = np.clip(flat[finite], 0.0, 1.0)
    order = np.argsort(vals, kind="stable")
    svals = vals[order]

    raw_bh = m * svals / np.arange(1.0, m + 1.0, dtype=np.float64)
    bh_sorted = np.minimum(np.minimum.accumulate(raw_bh[::-1])[::-1], 1.0)

    raw_holm = (m - np.arange(0.0, m, dtype=np.float64)) * svals
    holm_sorted = np.minimum(np.maximum.accumulate(raw_holm), 1.0)

    out_bh[idx[order]] = bh_sorted
    out_holm[idx[order]] = holm_sorted
    return out_bh.reshape(shape), out_holm.reshape(shape)
