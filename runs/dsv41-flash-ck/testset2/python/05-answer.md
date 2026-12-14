<!-- profile=dsv41-flash-ck qid=5 wall=205 completion_tokens=320 rounds=2 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:26:00Z -->

<!-- tool transcript (not submitted) -->
```
Read prompt. Computed span and L, g0 = mean(e^2), and each g_k via vectorized searchsorted
on dates - k (at most one i per j because dates are strictly increasing), zero when no pair.
Evaluated g0 + 2 * sum (1-k/(L+1)) g_k cos(2 pi f k) via outer product of freqs and lags.
Handled n=0 (NaN vector), n=1/L=0 (g0 = e[0]^2) and max_lag=0. Verified against brute-force
pair loops, no-pair lags, n=6000 L=20 speed (1 ms), and input preservation.
```

<!-- answer -->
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
