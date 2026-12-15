<!-- profile=gpt-6-luna-low-ck qid=13 ts=2026-12-15T13:31:42+01:00 -->
<!-- answer -->
import numpy as np

def q_band(P_obs, P_null, freqs, lo, hi, delta_f):
    P_obs = np.asarray(P_obs, dtype=np.float64)
    P_null = np.asarray(P_null, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)
    selected = (freqs >= lo - 1e-12) & (freqs <= hi + 1e-12)
    if np.count_nonzero(selected) < 2:
        return np.nan, np.nan, np.nan
    f = freqs[selected]
    q = np.trapezoid(P_obs[selected], x=f) / delta_f
    band = P_null[:, selected]
    kept = np.all(np.isfinite(band), axis=1)
    band = band[kept]
    b = band.shape[0]
    if b < 2:
        return float(q), np.nan, np.nan
    rep = np.trapezoid(band, x=f, axis=1) / delta_f
    se = np.std(rep, ddof=1) / np.sqrt(b)
    p = (1 + np.count_nonzero(rep >= q)) / (b + 1)
    return float(q), float(se), float(p)
