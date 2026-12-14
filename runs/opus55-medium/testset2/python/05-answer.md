<!-- profile=opus55-medium qid=5 wall=20 completion_tokens=1600 rounds=3 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:47:53Z -->

<!-- tool transcript (not submitted) -->
For each lag k<=L: searchsorted(dates, dates+k) locates the unique partner (strictly increasing integer dates), mean of products over hits or 0. O(nL log n), no n x n. Bartlett weights, cos(2*pi*mod(f*k,1)) matrix (m,L) @ weights. n=0 -> NaN, L=0 -> g0. Tested vs O(n^2) pairwise reference (4e-16), lags with no pairs, n=0, n=1, max_lag=0, n=6000 L=20 500 freqs in 2 ms.

<!-- answer -->
import numpy as np

def bt_spectrum(dates, e, freqs, max_lag):
    dates = np.asarray(dates, dtype=float).reshape(-1)
    e = np.asarray(e, dtype=float).reshape(-1)
    f = np.asarray(freqs, dtype=float).reshape(-1)
    n = e.size
    if n == 0:
        return np.full(f.shape, np.nan)
    span = int(round(dates[-1] - dates[0]))
    L = max(int(min(max_lag, span)), 0)
    g0 = np.mean(e * e)
    if L == 0:
        return np.full(f.shape, g0)
    di = np.rint(dates).astype(np.int64)
    k = np.arange(1, L + 1)
    g = np.zeros(L)
    for kk in k:
        j = np.searchsorted(di, di + kk)
        jc = np.minimum(j, n - 1)
        hit = (j < n) & (di[jc] == di + kk)
        if hit.any():
            g[kk - 1] = np.mean(e[hit] * e[jc[hit]])
    w = (1.0 - k / (L + 1.0)) * g
    ang = 2.0 * np.pi * np.mod(np.outer(f, k), 1.0)
    return g0 + 2.0 * (np.cos(ang) @ w)
