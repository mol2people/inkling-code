<!-- profile=llama33-70b-ck qid=13 ts=2026-12-16T00:30:14+0100 -->
<!-- answer -->
import numpy as np


def q_band(P_obs, P_null, freqs, lo, hi, delta_f):
    P_obs = np.asarray(P_obs, dtype=np.float64)
    P_null = np.asarray(P_null, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)
    if P_null.ndim == 1:
        P_null = P_null[None, :]
    mask = (freqs >= float(lo) - 1e-12) & (freqs <= float(hi) + 1e-12)
    if int(np.sum(mask)) < 2:
        return (float("nan"), float("nan"), float("nan"))
    f = freqs[mask]
    obs = P_obs[mask]

    def band_integral(y):
        return float(np.sum(0.5 * (y[:-1] + y[1:]) * np.diff(f))) / float(delta_f)

    q = band_integral(obs)
    null_band = P_null[:, mask]
    good = np.all(np.isfinite(null_band), axis=1)
    kept = null_band[good]
    b = kept.shape[0]
    if b < 2:
        return (q, float("nan"), float("nan"))
    integrals = np.sum(0.5 * (kept[:, :-1] + kept[:, 1:]) * np.diff(f), axis=1)
    rep = integrals / float(delta_f)
    se = float(np.std(rep, ddof=1) / np.sqrt(b))
    p = float((1 + int(np.sum(rep >= q))) / (b + 1))
    return (q, se, p)
