<!-- profile=sonnet55_low qid=5 wall=12 completion_tokens=700 rounds=1 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:39:37Z -->

<!-- tool transcript (not submitted) -->
Lag-k products found by searchsorted(dates, dates+k) and exact date match: O(L n log n), O(n) memory, no n x n array. Weights/cosines via outer(f,k) @ w. Checked against O(n^2) pair loop for max_lag 0,1,20,1000 (<=2e-13, rounding only), n=0 -> NaN, n=1 -> e0^2, gap series with lags having no pairs (g_k=0), n=6000, L=20 runs.

<!-- answer -->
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
