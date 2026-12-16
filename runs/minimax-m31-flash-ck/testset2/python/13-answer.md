<!-- profile=minimax-m31-flash-ck qid=13 ts=2026-12-16T00:52:49+01:00 -->
<!-- answer -->
import numpy as np


def q_band(P_obs, P_null, freqs, lo, hi, delta_f):
    """Band power of the observed spectrum against null replicates.

    Frequencies with lo - 1e-12 <= f <= hi + 1e-12 are selected; the band
    power is the trapezoidal integral of P_obs over them divided by
    delta_f.  Null rows holding a non-finite value inside the band are
    dropped, and the returned standard error is std(rep, ddof=1)/sqrt(b) of
    the replicate band powers while the p-value is
    (1 + #{rep >= q}) / (b + 1).

    Fewer than two selected frequencies give three NaNs and fewer than two
    usable null rows give (q, NaN, NaN).  Cost is O(nb |f|).
    """
    P_obs = np.atleast_1d(np.asarray(P_obs, dtype=np.float64))
    P_null = np.asarray(P_null, dtype=np.float64)
    freqs = np.atleast_1d(np.asarray(freqs, dtype=np.float64))

    sel = (freqs >= lo - 1e-12) & (freqs <= hi + 1e-12)
    if int(np.count_nonzero(sel)) < 2:
        return np.nan, np.nan, np.nan

    fs = freqs[sel]
    q = float(np.trapezoid(P_obs[sel], x=fs) / delta_f)

    band = P_null[:, sel]
    rows = np.all(np.isfinite(band), axis=1)
    b = int(np.count_nonzero(rows))
    if b < 2:
        return q, np.nan, np.nan

    rep = np.trapezoid(band[rows], x=fs, axis=1) / delta_f
    se = float(np.std(rep, ddof=1) / np.sqrt(b))
    p = float((1.0 + np.count_nonzero(rep >= q)) / (b + 1.0))
    return q, se, p
