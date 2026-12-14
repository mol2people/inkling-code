<!-- profile=qwen38-27b-ck qid=5 wall=240 completion_tokens=1800 rounds=1 execs=2 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T01:20:00+00:00 -->

<!-- tool transcript (not submitted) -->
```
g0 = mean(e^2); for k=1..L (L=min(max_lag, span)), each i has at most one j
with dates[j]-dates[i]=k (dates strictly increasing integers), found by
searchsorted(dates, dates+k) plus an equality check; g_k = mean(e_i e_j) over
matched i, 0 otherwise. Spectrum = g0 + 2*sum_k (1-k/(L+1)) g_k cos(2 pi f k),
vectorized as a (K, L) cosine matrix @ weighted g. n=0 -> all NaN; n=1 gives
L=0 and hence e[0]^2 at every frequency (spec-consistent). Verified vs a
naive O(n^2 L) pairwise reference on 12 random cases, n=0/n=1 edge cases, and
timed n=6000, L=20 (~1 ms, no n x n allocation).
```

<!-- answer -->
import numpy as np

def bt_spectrum(dates, e, freqs, max_lag):
    """Bartlett-smoothed periodogram at each frequency (cycles/day).

    g0 = mean(e^2); g_k is the mean of e_i e_j over pairs i < j with
    dates[j] - dates[i] == k (0 when none), k = 1..L with L = min(max_lag,
    round(span)); each frequency f returns g0 + 2*sum_k (1 - k/(L+1)) g_k
    cos(2 pi f k). Pairs at lag k are located with searchsorted (dates are
    strictly increasing), so memory is O(n) per lag, never n x n. n = 0 gives
    NaN everywhere; n = 1 has L = 0 and returns e[0]^2 at every frequency.
    """
    dates = np.asarray(dates, dtype=np.float64)
    e = np.asarray(e, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)
    n = e.size
    K = freqs.size
    if n == 0:
        return np.full(K, np.nan)

    span = int(round(dates[-1] - dates[0]))
    L = min(int(max_lag), span)
    g0 = float(np.mean(e * e))
    if L <= 0:
        return np.full(K, g0)

    g = np.zeros(L + 1)
    g[0] = g0
    for k in range(1, L + 1):
        targets = dates + k
        j = np.searchsorted(dates, targets, side='left')
        valid = j < n
        j2 = np.where(valid, j, 0)
        match = valid & (dates[j2] == targets)
        if match.any():
            g[k] = float(np.mean(e[match] * e[j2[match]]))

    ks = np.arange(1, L + 1, dtype=np.float64)
    w = (1.0 - ks / (L + 1)) * g[1:]
    cos = np.cos(2.0 * np.pi * np.outer(freqs, ks))
    return g0 + 2.0 * (cos @ w)
