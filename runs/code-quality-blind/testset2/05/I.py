import numpy as np

def bt_spectrum(dates, e, freqs, max_lag):
    dates = np.asarray(dates, dtype=float)
    e = np.asarray(e, dtype=float)
    f = np.asarray(freqs, dtype=float).ravel()
    n = e.shape[0]
    if n == 0:
        return np.full(f.shape, np.nan)
    g0 = np.mean(e * e)
    span = int(round(dates[-1] - dates[0]))
    L = max(min(int(max_lag), span), 0)
    out = np.full(f.shape, g0)
    if L == 0:
        return out
    g = np.zeros(L)
    for k in range(1, L + 1):
        j = np.searchsorted(dates, dates + k)       # position of the date exactly k days later
        j[j == n] = n - 1
        hit = dates[j] == dates + k
        if hit.any():
            i = np.flatnonzero(hit)
            g[k - 1] = np.mean(e[i] * e[j[i]])
    k = np.arange(1, L + 1)
    w = 2.0 * (1.0 - k / (L + 1.0)) * g
    return g0 + np.cos(2.0 * np.pi * np.outer(f, k)) @ w