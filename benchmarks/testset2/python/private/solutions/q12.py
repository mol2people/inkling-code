import numpy as np


def supplier_weight(dates, s, e):
    dates = np.asarray(dates, dtype=np.int64)
    s = np.asarray(s, dtype=np.float64)
    e = np.asarray(e, dtype=np.float64)
    ok = np.isfinite(s) & np.isfinite(e)
    if int(np.count_nonzero(ok)) < 6:
        return float("nan")
    d = dates[ok]
    ds_raw = s[ok]
    de_raw = e[ok]
    dt = np.diff(d)
    near = (dt >= 1) & (dt <= 3)
    if int(np.count_nonzero(near)) < 5:
        return float("nan")
    scale = np.sqrt(dt[near].astype(np.float64))
    ds = np.diff(ds_raw)[near] / scale
    de = np.diff(de_raw)[near] / scale
    dp = de - ds
    denom = float(np.var(dp, ddof=1))
    if not np.isfinite(denom) or denom <= 1e-10:
        return float("nan")
    cov = float(np.cov(de, dp, ddof=1)[0, 1])
    if not np.isfinite(cov):
        return float("nan")
    return float(np.clip(cov / denom, 0.0, 1.0))
