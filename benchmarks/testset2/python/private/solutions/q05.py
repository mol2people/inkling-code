import numpy as np


def bt_spectrum(dates, e, freqs, max_lag):
    t = np.asarray(dates, dtype=np.float64)
    e = np.asarray(e, dtype=np.float64)
    f = np.asarray(freqs, dtype=np.float64)
    n = e.size
    if n == 0:
        return np.full(f.shape, np.nan)
    span = int(round(float(t[-1] - t[0])))
    L = int(min(int(max_lag), span))
    prod = np.zeros(L + 1, dtype=np.float64)
    cnt = np.zeros(L + 1, dtype=np.int64)
    for i in range(n - 1):
        dt = t[i + 1:] - t[i]
        keep = dt <= L
        if not np.any(keep):
            continue
        lag = np.rint(dt[keep]).astype(np.int64)
        prod += np.bincount(lag, weights=e[i] * e[i + 1:][keep], minlength=L + 1)
        cnt += np.bincount(lag, minlength=L + 1)
    g0 = float(np.mean(e * e))
    g = np.zeros(L + 1, dtype=np.float64)
    nz = cnt > 0
    g[nz] = prod[nz] / cnt[nz]
    g[0] = g0
    k = np.arange(1, L + 1, dtype=np.float64)
    w = 1.0 - k / (L + 1.0)
    terms = w * g[1:] * np.cos(2.0 * np.pi * np.outer(f, k))
    return g0 + 2.0 * terms.sum(axis=1)
