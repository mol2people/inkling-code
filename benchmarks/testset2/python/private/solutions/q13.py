import numpy as np


def q_band(P_obs, P_null, freqs, lo, hi, delta_f):
    P = np.asarray(P_obs, dtype=np.float64)
    Q = np.asarray(P_null, dtype=np.float64)
    f = np.asarray(freqs, dtype=np.float64)
    mask = (f >= lo - 1e-12) & (f <= hi + 1e-12)
    if int(np.count_nonzero(mask)) < 2:
        return float("nan"), float("nan"), float("nan")
    fm = f[mask]
    q = float(np.trapezoid(P[mask], fm) / delta_f)
    R = Q[:, mask]
    R = R[np.isfinite(R).all(axis=1)]
    b = int(R.shape[0])
    if b < 2:
        return q, float("nan"), float("nan")
    reps = np.trapezoid(R, fm, axis=1) / delta_f
    se = float(np.std(reps, ddof=1) / np.sqrt(b))
    p = float((1.0 + np.count_nonzero(reps >= q)) / (b + 1.0))
    return q, se, p
