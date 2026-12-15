import numpy as np


def bt_spectrum(dates, e, freqs, max_lag):
    """Bartlett spectrum.

    dates: strictly increasing integer-valued day vector (n,)
    e: aligned series (n,)
    freqs: nonempty array of frequencies in cycles/day
    max_lag: requested maximum lag

    Returns an array with value g0 + 2*sum_k (1 - k/(L+1))*g_k*cos(2*pi*f*k)
    at each frequency, where g0 is mean(e*e) and g_k is the mean of e_i*e_j
    over pairs with dates[j]-dates[i] == k (0 when no pair has that lag).
    """
    dates = np.asarray(dates)
    e = np.asarray(e, dtype=float)
    freqs = np.asarray(freqs, dtype=float).reshape(-1)
    n = dates.shape[0]
    m = freqs.shape[0]
    if n == 0:
        return np.full(m, np.nan)
    span = int(round(dates[-1] - dates[0]))
    L = int(min(max_lag, span))
    g0 = float(np.mean(e * e))
    if L < 1:
        # n == 1 or max_lag <= 0: every frequency returns g0 (== e[0]**2 for n == 1)
        return np.full(m, g0)
    idx_of_date = {}
    for i in range(n):
        idx_of_date[dates[i]] = i
    g = np.zeros(L)
    for k in range(1, L + 1):
        s = 0.0
        c = 0
        for i in range(n):
            j = idx_of_date.get(dates[i] + k)
            if j is not None:
                s += e[i] * e[j]
                c += 1
        g[k - 1] = s / c if c > 0 else 0.0
    ks = np.arange(1, L + 1, dtype=float)
    weights = (1.0 - ks / (L + 1.0)) * g
    cos = np.cos(2.0 * np.pi * np.outer(freqs, ks))
    return g0 + 2.0 * (cos @ weights)
