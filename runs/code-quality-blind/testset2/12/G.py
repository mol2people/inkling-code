import numpy as np


def supplier_weight(dates, s, e):
    """Noise-ratio weight: slope of de on dp = de - ds over consecutive kept
    gaps dt in 1..3 with scale sqrt(dt), i.e. cov(de, dp)/var(dp) with
    ddof=1, clipped to [0, 1]. Returns NaN when fewer than 6 kept points,
    fewer than 5 valid gaps, or a non-finite/<=1e-10 denominator or
    non-finite numerator."""
    d = np.asarray(dates, dtype=float).ravel()
    sv = np.asarray(s, dtype=float).ravel()
    ev = np.asarray(e, dtype=float).ravel()
    n = min(d.size, sv.size, ev.size)
    d, sv, ev = d[:n], sv[:n], ev[:n]
    keep = np.isfinite(sv) & np.isfinite(ev)
    if keep.sum() < 6:
        return np.nan
    dk = d[keep]
    dt = np.diff(dk)
    sel = (dt >= 1) & (dt <= 3)
    if sel.sum() < 5:
        return np.nan
    scale = np.sqrt(dt[sel])
    ds = np.diff(sv[keep])[sel] / scale
    de = np.diff(ev[keep])[sel] / scale
    dp = de - ds
    k = dp.size
    dpc = dp - dp.mean()
    dec = de - de.mean()
    denom = (dpc @ dpc) / (k - 1)
    if not np.isfinite(denom) or denom <= 1e-10:
        return np.nan
    num = (dec @ dpc) / (k - 1)
    if not np.isfinite(num):
        return np.nan
    return float(np.clip(num / denom, 0.0, 1.0))