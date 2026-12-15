import numpy as np


def supplier_weight(dates, s, e):
    """Return the supplier noise-ratio weight in [0, 1], or NaN.

    The three vectors are aligned to their common length. Only indices with
    finite s and e are kept (at least 6 points). Consecutive kept-date gaps in
    [1, 3] are used (at least 5 gaps). The result is the clipped ratio of the
    ddof=1 covariance of de and dp to the ddof=1 variance of dp.
    """
    dates = np.asarray(dates)
    s = np.asarray(s, dtype=np.float64)
    e = np.asarray(e, dtype=np.float64)
    n = min(len(dates), len(s), len(e))
    dates = dates[:n]
    s = s[:n]
    e = e[:n]

    mask = np.isfinite(s) & np.isfinite(e)
    if int(mask.sum()) < 6:
        return float(np.nan)

    kd = dates[mask]
    ks = s[mask]
    ke = e[mask]
    dt = kd[1:] - kd[:-1]
    delta_s = ks[1:] - ks[:-1]
    delta_e = ke[1:] - ke[:-1]

    valid = (dt >= 1) & (dt <= 3)
    if int(valid.sum()) < 5:
        return float(np.nan)

    dt = dt[valid].astype(np.float64)
    scale = np.sqrt(dt)
    ds = delta_s[valid] / scale
    de = delta_e[valid] / scale
    dp = de - ds
    m = dp.size

    denom = np.var(dp, ddof=1)
    if not np.isfinite(denom) or denom <= 1e-10:
        return float(np.nan)

    num = np.dot(de - de.mean(), dp - dp.mean()) / (m - 1)
    if not np.isfinite(num):
        return float(np.nan)

    val = num / denom
    if not np.isfinite(val):
        return float(np.nan)

    return float(np.clip(val, 0.0, 1.0))
