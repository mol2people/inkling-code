<!-- profile=gpt-oss-120b-ck qid=8 ts=2026-12-16T15:13:00 -->
<!-- answer -->
import numpy as np

def adjust_pvalues(p: np.ndarray):
    """Return Benjamini‑Hochberg and Holm adjusted p‑values.
    Non‑finite entries remain NaN; ties receive identical adjustments.
    """
    p = np.asarray(p, dtype=np.float64)
    out_bh = np.full_like(p, np.nan)
    out_holm = np.full_like(p, np.nan)
    mask = np.isfinite(p)
    if not np.any(mask):
        return out_bh, out_holm
    p_fin = np.clip(p[mask], 0.0, 1.0)
    order = np.argsort(p_fin, kind='mergesort')  # stable for ties
    sorted_p = p_fin[order]
    m = sorted_p.size
    # BH
    bh_vals = m * sorted_p / np.arange(1, m + 1)
    bh_rev = np.minimum.accumulate(bh_vals[::-1])[::-1]
    bh_adj = np.clip(bh_rev, 0.0, 1.0)
    # Holm
    holm_vals = (m - np.arange(m) ) * sorted_p
    holm_cum = np.maximum.accumulate(holm_vals)
    holm_adj = np.clip(holm_cum, 0.0, 1.0)
    # map back to original positions
    inv_order = np.empty_like(order)
    inv_order[order] = np.arange(m)
    out_bh_flat = bh_adj[inv_order]
    out_holm_flat = holm_adj[inv_order]
    out_bh[mask] = out_bh_flat
    out_holm[mask] = out_holm_flat
    return out_bh, out_holm
