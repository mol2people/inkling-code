<!-- profile=gpt-oss-120b-ck qid=12 ts=2026-12-16T15:17:00 -->
<!-- answer -->
import numpy as np

def supplier_weight(dates: np.ndarray, s: np.ndarray, e: np.ndarray):
    """Noise‑ratio weight based on consecutive gaps of size 1‑3.
    Returns a scalar in [0,1] or NaN.
    """
    dates = np.asarray(dates, dtype=np.int64)
    s = np.asarray(s, dtype=np.float64)
    e = np.asarray(e, dtype=np.float64)
    mask = np.isfinite(s) & np.isfinite(e)
    if np.count_nonzero(mask) < 6:
        return np.nan
    dates_k = dates[mask]
    s_k = s[mask]
    e_k = e[mask]
    # compute gaps between consecutive kept points
    diffs = np.diff(dates_k)
    gap_mask = (diffs >= 1) & (diffs <= 3)
    if np.count_nonzero(gap_mask) < 5:
        return np.nan
    dt = diffs[gap_mask].astype(np.float64)
    scale = np.sqrt(dt)
    delta_s = np.diff(s_k)[gap_mask] / scale
    delta_e = np.diff(e_k)[gap_mask] / scale
    ds = delta_s
    de = delta_e
    dp = de - ds
    denom = np.var(dp, ddof=1)
    if not np.isfinite(denom) or denom <= 1e-10:
        return np.nan
    num = np.cov(de, dp, ddof=1)[0, 1]
    if not np.isfinite(num):
        return np.nan
    w = np.clip(num / denom, 0.0, 1.0)
    return float(w)
