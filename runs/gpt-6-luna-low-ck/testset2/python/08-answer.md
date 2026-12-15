<!-- profile=gpt-6-luna-low-ck qid=8 ts=2026-12-15T13:31:42+01:00 -->
<!-- answer -->
import numpy as np

def adjust_pvalues(p):
    p = np.asarray(p, dtype=np.float64)
    bh = np.full(p.shape, np.nan, dtype=np.float64)
    holm = np.full(p.shape, np.nan, dtype=np.float64)
    flat = p.ravel()
    valid = np.isfinite(flat)
    m = int(np.count_nonzero(valid))
    if m == 0:
        return bh, holm
    vals = np.clip(flat[valid], 0.0, 1.0)
    order = np.argsort(vals, kind='stable')
    sorted_vals = vals[order]
    ranks = np.arange(1, m + 1, dtype=np.float64)
    bh_sorted = np.minimum.accumulate((m * sorted_vals / ranks)[::-1])[::-1]
    holm_sorted = np.maximum.accumulate((m - ranks + 1.0) * sorted_vals)
    inverse = np.empty(m, dtype=np.int64)
    inverse[order] = np.arange(m)
    bh.ravel()[valid] = np.minimum(bh_sorted[inverse], 1.0)
    holm.ravel()[valid] = np.minimum(holm_sorted[inverse], 1.0)
    return bh, holm
