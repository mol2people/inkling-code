import numpy as np


def q_band(P_obs, P_null, freqs, lo, hi, delta_f):
    """Band power contrast: q = trapezoid(P_obs over [lo, hi]) / delta_f,
    se = std(rep, ddof=1)/sqrt(b) and p = (1 + #{rep >= q})/(b+1) over null
    rows kept when finite throughout the band. Fewer than two selected
    frequencies or fewer than two kept rows give NaN for se and p."""
    P_obs = np.asarray(P_obs, dtype=float).ravel()
    P_null = np.asarray(P_null, dtype=float)
    fr = np.asarray(freqs, dtype=float).ravel()
    sel = (fr >= lo - 1e-12) & (fr <= hi + 1e-12)
    if sel.sum() < 2:
        return np.nan, np.nan, np.nan
    xs = fr[sel]
    q = np.trapezoid(P_obs[sel], xs) / delta_f
    band = P_null[:, sel]
    keep = np.all(np.isfinite(band), axis=1)
    reps = band[keep]
    b = reps.shape[0]
    if b < 2:
        return q, np.nan, np.nan
    rep = np.trapezoid(reps, xs, axis=1) / delta_f
    se = np.std(rep, ddof=1) / np.sqrt(b)
    p = (1.0 + np.count_nonzero(rep >= q)) / (b + 1.0)
    return q, se, p