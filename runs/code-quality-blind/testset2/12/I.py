import numpy as np


def supplier_weight(dates, s, e):
    """Regression weight for a supplier's two series, clipped to [0, 1].

    Keeps the indices where both s and e are finite and requires at least
    6 kept points. Over consecutive kept-date gaps dt with 1 <= dt <= 3
    (requiring at least 5 such gaps), forms ds = delta_s/sqrt(dt),
    de = delta_e/sqrt(dt), dp = de - ds. Returns NaN if the sample
    variance of dp (ddof=1) is non-finite or <= 1e-10, or if the sample
    covariance of de and dp (ddof=1) is non-finite; otherwise returns
    clip(cov/var, 0, 1) as a float. Inputs are preserved.
    """
    s = np.asarray(s, dtype=np.float64)
    e = np.asarray(e, dtype=np.float64)
    keep = np.isfinite(s) & np.isfinite(e)
    idx = np.flatnonzero(keep)
    if idx.size < 6:
        return float('nan')
    dt_raw = np.diff(np.asarray(dates)[idx])
    ok = (dt_raw >= 1) & (dt_raw <= 3)
    if int(ok.sum()) < 5:
        return float('nan')
    dt = dt_raw[ok].astype(np.float64)
    scale = np.sqrt(dt)
    ds = np.diff(s[idx])[ok] / scale
    de = np.diff(e[idx])[ok] / scale
    dp = de - ds
    denom = float(np.var(dp, ddof=1))
    if not np.isfinite(denom) or denom <= 1e-10:
        return float('nan')
    m = dp.size
    num = float(np.sum((de - de.mean()) * (dp - dp.mean())) / (m - 1))
    if not np.isfinite(num):
        return float('nan')
    return float(np.clip(num / denom, 0.0, 1.0))