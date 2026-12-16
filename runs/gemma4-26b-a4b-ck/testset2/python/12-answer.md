<!-- profile=gemma4-26b-a4b-ck qid=12 ts=2026-12-16T00:52:08+0100 -->
<!-- answer -->
import numpy as np


def supplier_weight(dates, s, e):
    dates_arr = np.asarray(dates, dtype=np.float64).ravel()
    s_arr = np.asarray(s, dtype=np.float64).ravel()
    e_arr = np.asarray(e, dtype=np.float64).ravel()
    m = min(dates_arr.size, s_arr.size, e_arr.size)
    dates_arr = dates_arr[:m]
    s_arr = s_arr[:m]
    e_arr = e_arr[:m]
    keep = np.isfinite(s_arr) & np.isfinite(e_arr)
    if int(np.count_nonzero(keep)) < 6:
        return float("nan")
    d = dates_arr[keep]
    sk = s_arr[keep]
    ek = e_arr[keep]
    dt = np.diff(d)
    delta_s = np.diff(sk)
    delta_e = np.diff(ek)
    good = (dt >= 1.0) & (dt <= 3.0)
    if int(np.count_nonzero(good)) < 5:
        return float("nan")
    dt = dt[good]
    delta_s = delta_s[good]
    delta_e = delta_e[good]
    scale = np.sqrt(dt)
    ds = delta_s / scale
    de = delta_e / scale
    dp = de - ds
    denom = float(np.var(dp, ddof=1))
    if not np.isfinite(denom) or denom <= 1e-10:
        return float("nan")
    de_c = de - np.mean(de)
    dp_c = dp - np.mean(dp)
    num = float(np.dot(de_c, dp_c) / (dp.size - 1))
    if not np.isfinite(num):
        return float("nan")
    val = num / denom
    if val < 0.0:
        val = 0.0
    elif val > 1.0:
        val = 1.0
    return float(val)
