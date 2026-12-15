import numpy as np


def q_band(P_obs, P_null, freqs, lo, hi, delta_f):
    P_obs = np.asarray(P_obs, dtype=np.float64)
    P_null = np.asarray(P_null, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)

    band = (freqs >= lo - 1e-12) & (freqs <= hi + 1e-12)
    if int(band.sum()) < 2:
        return np.nan, np.nan, np.nan

    x = freqs[band]
    try:
        trapezoid = np.trapezoid
    except AttributeError:
        trapezoid = np.trapz

    if P_obs.ndim == 1:
        q = float(trapezoid(P_obs[band], x=x) / delta_f)
    else:
        q_vals = trapezoid(P_obs[:, band], x=x, axis=-1) / delta_f
        q = float(q_vals.reshape(-1)[0]) if q_vals.size == 1 else q_vals

    kept_data = P_null[:, band]
    finite = np.isfinite(kept_data).all(axis=1)
    b = int(finite.sum())
    if b < 2:
        return q, np.nan, np.nan

    rep = trapezoid(kept_data[finite], x=x, axis=-1) / delta_f
    se = float(np.std(rep, ddof=1) / np.sqrt(b))
    p = float((1.0 + np.count_nonzero(rep >= q)) / (b + 1))
    return q, se, p
