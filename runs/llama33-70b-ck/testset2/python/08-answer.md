<!-- profile=llama33-70b-ck qid=8 ts=2026-12-16T00:34:22+01:00 -->
<!-- answer -->
import numpy as np


def adjust_pvalues(p):
    arr = np.asarray(p, dtype=np.float64)
    shape = arr.shape
    flat = np.array(arr, dtype=np.float64, copy=True).reshape(-1)

    bh_out = np.full(shape, np.nan, dtype=np.float64)
    holm_out = np.full(shape, np.nan, dtype=np.float64)

    finite = np.isfinite(flat)
    if not np.any(finite):
        return bh_out, holm_out

    m = int(np.count_nonzero(finite))
    vals = np.clip(flat[finite], 0.0, 1.0)

    order = np.argsort(vals, kind="mergesort")
    sorted_vals = vals[order]

    ranks = np.arange(1, m + 1, dtype=np.float64)
    raw_bh = (m * sorted_vals) / ranks
    bh_sorted = np.minimum.accumulate(raw_bh[::-1])[::-1]
    np.minimum(bh_sorted, 1.0, out=bh_sorted)

    holm_factors = (m - np.arange(m, dtype=np.float64))
    raw_holm = holm_factors * sorted_vals
    holm_sorted = np.maximum.accumulate(raw_holm)
    np.minimum(holm_sorted, 1.0, out=holm_sorted)

    finite_idx = np.flatnonzero(finite)
    out_idx = finite_idx[order]

    bh_flat = np.full(flat.shape, np.nan, dtype=np.float64)
    holm_flat = np.full(flat.shape, np.nan, dtype=np.float64)
    bh_flat[out_idx] = bh_sorted
    holm_flat[out_idx] = holm_sorted

    return bh_flat.reshape(shape), holm_flat.reshape(shape)
