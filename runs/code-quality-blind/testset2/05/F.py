import numpy as np


def bt_spectrum(dates, e, freqs, max_lag):
    """Bartlett spectral estimate g0 + 2 sum_{k=1..L} (1-k/(L+1)) g_k cos(2 pi f k).

    Complexity: O(n L log n + nf L) time and O(n + nf L) memory; no n by n array is formed.
    Returns NaN for n=0 and e[0]**2 for n=1 (L=0); inputs are preserved.
    """
    dates = np.asarray(dates, dtype=np.int64)
    e = np.asarray(e, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)
    n = e.size
    nf = freqs.size
    if n == 0:
        return np.full(nf, np.nan, dtype=np.float64)
    g0 = float(np.mean(e * e))
    span = int(round(float(dates[-1] - dates[0])))
    L = int(min(int(max_lag), span))
    if L <= 0:
        return np.full(nf, g0, dtype=np.float64)
    g = np.zeros(L, dtype=np.float64)
    for k in range(1, L + 1):
        target = dates - k
        idx = np.searchsorted(dates, target, side="left")
        valid = idx < n
        idxc = np.where(valid, idx, 0)
        valid &= dates[idxc] == target
        if np.any(valid):
            g[k - 1] = np.mean(e[idxc[valid]] * e[valid])
    kk = np.arange(1, L + 1, dtype=np.float64)
    w = (1.0 - kk / (L + 1.0)) * g
    cosmat = np.cos(2.0 * np.pi * np.outer(freqs, kk))
    return g0 + 2.0 * (cosmat @ w)