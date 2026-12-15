import numpy as np

def q_band(P_obs, P_null, freqs, lo, hi, delta_f):
    P_obs = np.asarray(P_obs, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)
    P_null = np.asarray(P_null, dtype=np.float64)
    mask = (freqs >= lo - 1e-12) & (freqs <= hi + 1e-12)
    if np.count_nonzero(mask) < 2:
        return float('nan'), float('nan'), float('nan')
    f = freqs[mask]
    obs = P_obs[mask]
    dx = np.diff(f)
    q = float(np.sum(0.5 * (obs[1:] + obs[:-1]) * dx) / delta_f)
    band = P_null[:, mask]
    valid = np.all(np.isfinite(band), axis=1)
    idx = np.nonzero(valid)[0]
    b = idx.size
    if b < 2:
        return q, float('nan'), float('nan')
    rep = np.sum(0.5 * (band[idx, 1:] + band[idx, :-1]) * dx, axis=1) / delta_f
    se = float(np.std(rep, ddof=1) / np.sqrt(b))
    p = float((1 + np.count_nonzero(rep >= q)) / (b + 1))
    return q, se, p
