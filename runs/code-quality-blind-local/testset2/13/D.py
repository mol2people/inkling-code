import numpy as np


def _trapezoid(y, x):
    try:
        return np.trapezoid(y, x)
    except AttributeError:
        return np.trapz(y, x)


def q_band(P_obs, P_null, freqs, lo, hi, delta_f):
    """Band power contrast.

    q: trapezoidal integral of P_obs over [lo-1e-12, hi+1e-12] divided by delta_f.
    P_null rows are replicates; rows with any non-finite band value are dropped.
    se = std(rep, ddof=1)/sqrt(b); p = (1 + #{rep >= q})/(b+1).
    Returns (nan, nan, nan) if fewer than 2 frequencies are selected, or
    (q, nan, nan) if fewer than 2 rows survive.

    Complexity: O(n_band + b*n_band) time and O(b) extra memory; all finite
    arithmetic is double precision and no approximation beyond the exact
    trapezoid rule is used.
    """
    nan = float("nan")
    freqs = np.asarray(freqs, dtype=float)
    obs = np.asarray(P_obs, dtype=float)
    if obs.ndim == 2 and (obs.shape[0] == 1 or obs.shape[1] == 1):
        obs = obs.ravel()

    null = np.asarray(P_null, dtype=float)
    if null.ndim == 1:
        null = null[None, :]

    mask = (freqs >= lo - 1e-12) & (freqs <= hi + 1e-12)
    if np.count_nonzero(mask) < 2:
        return (nan, nan, nan)
    fb = freqs[mask]

    q = float(_trapezoid(obs[mask], fb) / delta_f)

    reps = []
    for row in null:
        rb = row[mask]
        if not np.all(np.isfinite(rb)):
            continue
        reps.append(_trapezoid(rb, fb) / delta_f)

    b = len(reps)
    if b < 2:
        return (q, nan, nan)

    rep = np.asarray(reps, dtype=float)
    se = float(np.std(rep, ddof=1) / np.sqrt(b))
    p = float((1.0 + np.sum(rep >= q)) / (b + 1.0))
    return (q, se, p)
