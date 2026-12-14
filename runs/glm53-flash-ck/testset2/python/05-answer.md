<!-- profile=glm53-flash-ck qid=5 wall=240 completion_tokens=450 rounds=1 execs=2 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:22:24Z -->

<!-- tool transcript (not submitted) -->
For each lag k (1..L, L = min(max_lag, span)) the partner index of each date is found with searchsorted on the sorted dates, so pairs with exact calendar lag k are located in O(n log n) and no n by n array is built; g_k is the mean of the matched products, skipped when no pair exists. The spectrum accumulates 2*(1 - k/(L+1))*g_k*cos(2 pi f k) vectorized over frequencies on top of g0. n=0 returns NaN everywhere; n=1 gives span=L=0 so every frequency returns e[0]^2. Verified against an explicit double-loop reference on dense and sparse dates (1e-13), max_lag greater than span, empty and singleton inputs, and timed 6000 points with L=20 (3 ms).

<!-- answer -->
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
