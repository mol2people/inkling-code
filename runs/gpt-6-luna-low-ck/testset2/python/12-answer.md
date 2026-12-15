<!-- profile=gpt-6-luna-low-ck qid=12 ts=2026-12-15T13:31:42+01:00 -->
<!-- answer -->
import numpy as np

def supplier_weight(dates, s, e):
    dates = np.asarray(dates)
    s = np.asarray(s, dtype=np.float64)
    e = np.asarray(e, dtype=np.float64)
    keep = np.isfinite(s) & np.isfinite(e)
    dates = dates[keep]
    s = s[keep]
    e = e[keep]
    if s.size < 6:
        return np.nan
    dt = np.diff(dates).astype(np.float64)
    good = (dt >= 1) & (dt <= 3)
    if np.count_nonzero(good) < 5:
        return np.nan
    scale = np.sqrt(dt[good])
    ds = np.diff(s)[good] / scale
    de = np.diff(e)[good] / scale
    dp = de - ds
    denom = np.var(dp, ddof=1)
    if not np.isfinite(denom) or denom <= 1e-10:
        return np.nan
    num = np.cov(de, dp, ddof=1)[0, 1]
    if not np.isfinite(num):
        return np.nan
    return float(np.clip(num / denom, 0.0, 1.0))
