<!-- profile=gemma4-26b-a4b-ck qid=8 ts=2026-12-16T00:00:00Z -->
<!-- answer -->
import numpy as np

def adjust_pvalues(p):
    p = np.asanyarray(p)
    res_bh = np.full(p.shape, np.nan, dtype=np.float64)
    res_holm = np.full(p.shape, np.nan, dtype=np.float64)
    finite_mask = np.isfinite(p)
    if not np.any(finite_mask):
        return res_bh, res_holm
    p_finite = np.clip(p[finite_mask], 0, 1)
    m = len(p_finite)
    original_indices = np.where(finite_mask)[0]
    sorted_indices = np.argsort(p_finite)
    p_sorted = p_finite[sorted_indices]
    bh_sorted = np.zeros(m)
    current_min = np.inf
    for r in range(m - 1, -1, -1):
        val = (m * p_sorted[r]) / (r + 1)
        current_min = min(current_min, val)
        bh_sorted[r] = current_min
    bh_sorted = np.clip(bh_sorted, 0, 1)
    holm_sorted = np.zeros(m)
    for r in range(m):
        vals = [(m - rp) * p_sorted[rp] for rp in range(r + 1)]
        holm_sorted[r] = np.max(vals)
    holm_sorted = np.clip(holm_sorted, 0, 1)
    for r in range(m):
        orig_idx = original_indices[sorted_indices[r]]
        res_bh[orig_idx] = bh_sorted[r]
        res_holm[orig_idx] = holm_sorted[r]
    return res_bh, res_holm
