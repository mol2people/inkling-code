import numpy as np

def supplier_weight(dates, s, e):
    dates = np.asarray(dates)
    s = np.asarray(s, dtype=float)
    e = np.asarray(e, dtype=float)
    n = min(len(dates), len(s), len(e))
    dates = dates[:n]
    s = s[:n]
    e = e[:n]
    keep_idx = np.isfinite(s) & np.isfinite(e)
    d = dates[keep_idx]
    sv = s[keep_idx]
    ev = e[keep_idx]
    if len(sv) < 6:
        return float('nan')
    dts = np.diff(d).astype(float)
    gap_keep = (dts >= 1.0) & (dts <= 3.0)
    dts = dts[gap_keep]
    dsv = np.diff(sv)[gap_keep]
    dev = np.diff(ev)[gap_keep]
    if len(dts) < 5:
        return float('nan')
    scale = np.sqrt(dts)
    ds = dsv / scale
    de = dev / scale
    dp = de - ds
    denom = np.var(dp, ddof=1)
    if not np.isfinite(denom) or denom <= 1e-10:
        return float('nan')
    num = np.cov(de, dp, ddof=1)[0, 1]
    if not np.isfinite(num):
        return float('nan')
    return float(np.clip(num / denom, 0.0, 1.0))
