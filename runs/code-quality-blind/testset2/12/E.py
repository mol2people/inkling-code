import numpy as np

def supplier_weight(dates, s, e):
    dates = np.asarray(dates, dtype=float)
    s = np.asarray(s, dtype=float)
    e = np.asarray(e, dtype=float)
    keep = np.isfinite(s) & np.isfinite(e)
    if keep.sum() < 6:
        return float('nan')
    d, s, e = dates[keep], s[keep], e[keep]
    dt = np.diff(d)
    g = (dt >= 1) & (dt <= 3)
    if g.sum() < 5:
        return float('nan')
    scale = np.sqrt(dt[g])
    ds = np.diff(s)[g] / scale
    de = np.diff(e)[g] / scale
    dp = de - ds
    denom = np.var(dp, ddof=1)
    if not np.isfinite(denom) or denom <= 1e-10:
        return float('nan')
    num = np.sum((de - de.mean()) * (dp - dp.mean())) / (dp.size - 1)
    if not np.isfinite(num):
        return float('nan')
    return float(np.clip(num / denom, 0.0, 1.0))