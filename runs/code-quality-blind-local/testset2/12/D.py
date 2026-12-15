import numpy as np


def supplier_weight(dates, s, e):
    """Noise-ratio weight: sample covariance of (de, dp) over sample variance of dp.

    Aligns the three vectors, keeps indices where both s and e are finite (needs >= 6),
    uses consecutive kept-date gaps with 1 <= dt <= 3 (needs >= 5), scales deltas by
    sqrt(dt), and clips num/denom to [0, 1]. Returns NaN on degenerate/non-finite cases.
    Inputs are left unmodified.
    """
    dates = np.asarray(dates, dtype=float)
    s = np.asarray(s, dtype=float)
    e = np.asarray(e, dtype=float)

    mask = np.isfinite(s) & np.isfinite(e)
    d = dates[mask]
    sv = s[mask]
    ev = e[mask]
    if d.size < 6:
        return float("nan")

    dt = np.diff(d)
    ds = np.diff(sv)
    de = np.diff(ev)

    keep = (dt >= 1) & (dt <= 3)
    if np.count_nonzero(keep) < 5:
        return float("nan")

    dt = dt[keep]
    ds = ds[keep]
    de = de[keep]

    scale = np.sqrt(dt)
    ds = ds / scale
    de = de / scale
    dp = de - ds

    with np.errstate(over="ignore", invalid="ignore"):
        denom = np.var(dp, ddof=1)
        if not np.isfinite(denom) or denom <= 1e-10:
            return float("nan")
        num = np.cov(de, dp, ddof=1)[0, 1]
        if not np.isfinite(num):
            return float("nan")

    return float(np.clip(num / denom, 0.0, 1.0))
