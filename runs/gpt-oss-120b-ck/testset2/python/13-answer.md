<!-- profile=gpt-oss-120b-ck qid=13 ts=2026-12-16T15:18:00 -->
<!-- answer -->
import numpy as np

def q_band(P_obs: np.ndarray, P_null: np.ndarray, freqs: np.ndarray, lo: float, hi: float, delta_f: float):
    """Band‑power contrast with bootstrap null distribution.
    Returns (q, se, p).
    """
    P_obs = np.asarray(P_obs, dtype=np.float64)
    P_null = np.asarray(P_null, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)
    mask = (freqs >= lo - 1e-12) & (freqs <= hi + 1e-12)
    if np.count_nonzero(mask) < 2:
        return (np.nan, np.nan, np.nan)
    f_sel = freqs[mask]
    obs_sel = P_obs[mask]
    q = np.trapz(obs_sel, f_sel) / delta_f
    # filter replicates
    good_rows = np.all(np.isfinite(P_null[:, mask]), axis=1)
    reps = P_null[good_rows][:, mask]
    b = reps.shape[0]
    if b < 2:
        return (q, np.nan, np.nan)
    rep_vals = np.trapz(reps, f_sel, axis=1) / delta_f
    se = np.std(rep_vals, ddof=1) / np.sqrt(b)
    p = (1 + np.sum(rep_vals >= q)) / (b + 1)
    return (q, se, p)
