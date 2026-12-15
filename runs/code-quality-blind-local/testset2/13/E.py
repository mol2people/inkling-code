import numpy as np


def _trapz(y, x):
    """Trapezoidal rule of y over coordinates x along the last axis."""
    d = np.diff(x)
    return np.sum(0.5 * (y[..., 1:] + y[..., :-1]) * d, axis=-1)


def q_band(P_obs, P_null, freqs, lo, hi, delta_f):
    """Band power contrast: trapezoid integral of P_obs over the selected
    band divided by delta_f, with null-replicate standard error and p-value.

    Frequencies are selected with the inclusive tolerance window
    [lo - 1e-12, hi + 1e-12]; fewer than 2 selected frequencies yields
    (NaN, NaN, NaN). P_null rows are replicates aligned with freqs; rows
    containing any non-finite value inside the band are dropped. With b < 2
    kept replicates the result is (q, NaN, NaN); otherwise
    se = std(rep, ddof=1)/sqrt(b) and p = (1 + #{rep >= q})/(b + 1).
    Inputs are never modified.
    """
    P_obs = np.asarray(P_obs, dtype=np.float64)
    P_null = np.asarray(P_null, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)
    lo = float(lo)
    hi = float(hi)
    delta_f = float(delta_f)

    mask = (freqs >= lo - 1e-12) & (freqs <= hi + 1e-12)
    f = freqs[mask]
    if f.size < 2:
        return float('nan'), float('nan'), float('nan')

    q = float(_trapz(P_obs[mask], f) / delta_f)

    pn = P_null[:, mask]
    kept = pn[np.all(np.isfinite(pn), axis=1)]
    b = kept.shape[0]
    if b < 2:
        return q, float('nan'), float('nan')

    rep = _trapz(kept, f) / delta_f
    se = float(np.std(rep, ddof=1) / np.sqrt(b))
    p = float((1 + int(np.count_nonzero(rep >= q))) / (b + 1))
    return q, se, p
