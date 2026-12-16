<!-- profile=minimax-m31-flash-ck qid=12 ts=2026-12-16T00:52:49+01:00 -->
<!-- answer -->
import numpy as np


def supplier_weight(dates, s, e):
    """Noise-ratio weight from the co-movement of two series.

    Points where either series is not finite are dropped; at least six points
    and five consecutive gaps with dt in 1..3 are required.  With
    scale = sqrt(dt), ds = delta_s/scale, de = delta_e/scale and dp = de - ds,
    the weight is the sample covariance of de and dp divided by the sample
    variance of dp (both with ddof=1), clipped to [0, 1]; NaN is returned
    when the requirements fail or the denominator is non-finite or <= 1e-10.

    Cost is O(n) time and memory; the inputs are not modified.
    """
    dates = np.asarray(dates, dtype=np.float64).ravel()
    s = np.asarray(s, dtype=np.float64).ravel()
    e = np.asarray(e, dtype=np.float64).ravel()

    keep = np.isfinite(s) & np.isfinite(e)
    d = dates[keep]
    sv = s[keep]
    ev = e[keep]
    if d.size < 6:
        return np.nan

    dt = np.diff(d)
    ds_all = np.diff(sv)
    de_all = np.diff(ev)
    m = (dt >= 1) & (dt <= 3)
    if int(np.count_nonzero(m)) < 5:
        return np.nan

    scale = np.sqrt(dt[m])
    ds = ds_all[m] / scale
    de = de_all[m] / scale
    dp = de - ds

    k = dp.size
    dp_c = dp - dp.mean()
    de_c = de - de.mean()
    denom = float(dp_c @ dp_c) / (k - 1)
    if not np.isfinite(denom) or denom <= 1e-10:
        return np.nan
    num = float(de_c @ dp_c) / (k - 1)
    if not np.isfinite(num):
        return np.nan
    return float(np.clip(num / denom, 0.0, 1.0))
