import numpy as np


def bt_spectrum(dates, e, freqs, max_lag):
    """Bartlett-lagged autocovariance spectrum at frequencies f (cycles/day):
    g0 + 2 sum_{k=1..L} (1 - k/(L+1)) g_k cos(2 pi f k), with
    span = round(dates[-1]-dates[0]), L = min(max_lag, span), g0 = mean(e*e)
    and g_k the mean of e_i e_j over pairs i<j at exact calendar lag k
    (0 when no pair has that lag). O(L n log n) time, O(n) memory."""
    d = np.asarray(dates, dtype=float).ravel()
    ev = np.asarray(e, dtype=float).ravel()
    f = np.asarray(freqs, dtype=float).ravel()
    n = d.size
    if n == 0:
        return np.full(f.shape, np.nan)
    span = int(round(d[-1] - d[0]))
    L = int(min(max_lag, span))
    if L < 0:
        L = 0
    res = np.full(f.shape, float(np.mean(ev * ev)))
    for k in range(1, L + 1):
        j = np.searchsorted(d, d + k)
        ok = j < n
        jj = np.minimum(j, n - 1)
        match = ok & (d[jj] == d + k)
        if not match.any():
            continue
        ii = np.nonzero(match)[0]
        gk = float(np.mean(ev[ii] * ev[jj[match]]))
        res += 2.0 * (1.0 - k / (L + 1.0)) * gk * np.cos(2.0 * np.pi * f * k)
    return res