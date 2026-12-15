import numpy as np


def bt_spectrum(dates, e, freqs, max_lag):
    """Bartlett spectrum of an unevenly-sampled daily series.

    dates: strictly increasing integer-valued day vector (n,)
    e: aligned series (n,), cast to double precision
    freqs: nonempty frequencies in cycles/day
    max_lag: maximum lag considered

    Returns an array of the same shape as freqs:
        g0 + 2 * sum_{k=1..L} (1 - k/(L+1)) * g_k * cos(2*pi*f*k),
    where g0 = mean(e*e) and g_k is the mean of e_i*e_j over pairs i<j
    with dates[j]-dates[i]==k (0 if no such pair).
    For n=0 every frequency is NaN; for n=1 the result is e[0]**2.
    """
    dates = np.asarray(dates)
    e = np.asarray(e, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)
    n = dates.shape[0]

    if n == 0:
        return np.full(freqs.shape, np.nan, dtype=np.float64)

    span = round(int(dates[-1]) - int(dates[0]))
    L = min(int(max_lag), span)
    g0 = float(np.mean(e * e))

    if L <= 0:
        return np.full(freqs.shape, g0, dtype=np.float64)

    # Autocovariance-like coefficients g_k for k = 1..L.
    # Dates are strictly increasing, so for each i there is at most one
    # j with dates[j] == dates[i] + lag; searchsorted finds it in O(log n).
    g = np.zeros(L + 1, dtype=np.float64)
    for lag in range(1, L + 1):
        target = dates + lag
        j = np.searchsorted(dates, target)
        valid = (j < n) & (dates[np.minimum(j, n - 1)] == target)
        c = int(np.count_nonzero(valid))
        if c > 0:
            g[lag] = float(np.sum(e[valid] * e[j[valid]])) / c

    k = np.arange(1, L + 1, dtype=np.float64)
    w = (1.0 - k / (L + 1)) * g[1:]
    # n_freqs x L matrix only (no n x n allocation)
    return g0 + 2.0 * np.cos(2.0 * np.pi * np.outer(freqs, k)) @ w
