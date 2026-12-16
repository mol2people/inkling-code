<!-- profile=gemma4-26b-a4b-ck qid=13 ts=2026-12-16T00:50:14+0100 -->
<!-- answer -->
import numpy as np

try:
    _trapezoid = np.trapezoid
except AttributeError:
    _trapezoid = np.trapz


def q_band(P_obs, P_null, freqs, lo, hi, delta_f):
    """Select the band, form observed/null trapezoid integrals, and compute the one-sided empirical p-value.
    The work is O(n_freq * n_replicates) time and O(n_freq * n_replicates) memory dominated by the null band selection.
    All arithmetic uses float64; non-finite null replicates in the band are excluded before computing the standard error and p-value.
    """
    P_obs_arr = np.asarray(P_obs, dtype=np.float64)
    P_null_arr = np.asarray(P_null, dtype=np.float64)
    freqs_arr = np.asarray(freqs, dtype=np.float64)
    mask = (freqs_arr >= lo - 1e-12) & (freqs_arr <= hi + 1e-12)
    if np.count_nonzero(mask) < 2:
        return (float("nan"), float("nan"), float("nan"))
    f_band = freqs_arr[mask]
    q = float(_trapezoid(P_obs_arr[mask], f_band) / delta_f)
    null_band = P_null_arr[:, mask]
    finite_rows = np.all(np.isfinite(null_band), axis=1)
    kept = null_band[finite_rows]
    b = kept.shape[0]
    if b < 2:
        return (q, float("nan"), float("nan"))
    rep = _trapezoid(kept, f_band, axis=1) / delta_f
    se = float(np.std(rep, ddof=1) / np.sqrt(b))
    p = float((1 + np.count_nonzero(rep >= q)) / (b + 1))
    return (q, se, p)
