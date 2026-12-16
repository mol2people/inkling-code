<!-- profile=llama33-70b-ck qid=12 ts=2026-12-16T00:30:14+0100 -->
<!-- answer -->
import numpy as np


def supplier_weight(dates, s, e):
    dates = np.asarray(dates, dtype=np.float64)
    s = np.asarray(s, dtype=np.float64)
    e = np.asarray(e, dtype=np.float64)
    mask = np.isfinite(s) & np.isfinite(e)
    d = dates[mask]
    sk = s[mask]
    ek = e[mask]
    if d.size < 6:
        return float("nan")
    dt = np.diff(d)
    gap_mask = (dt >= 1) & (dt <= 3)
    if dt.shape[0] < 5 or int(np.sum(gap_mask)) < 5:
        return float("nan")
    dt = dt[gap_mask]
    ds_raw = np.diff(sk)[gap_mask]
    de_raw = np.diff(ek)[gap_mask]
    scale = np.sqrt(dt)
    ds = ds_raw / scale
    de = de_raw / scale
    dp = de - ds
    denom = float(np.var(dp, ddof=1))
    if not np.isfinite(denom) or denom <= 1e-10:
        return float("nan")
    de_c = de - np.mean(de)
    dp_c = dp - np.mean(dp)
    num = float(np.dot(de_c, dp_c) / (de.size - 1))
    if not np.isfinite(num):
        return float("nan")
    ratio = num / denom
    if not np.isfinite(ratio):
        return float("nan")
    return float(np.clip(ratio, 0.0, 1.0))
