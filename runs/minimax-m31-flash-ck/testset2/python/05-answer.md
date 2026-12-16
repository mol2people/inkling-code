<!-- profile=minimax-m31-flash-ck qid=5 ts=2026-12-16T00:52:49+01:00 -->
<!-- answer -->
import numpy as np


def bt_spectrum(dates, e, freqs, max_lag):
    """Bartlett (tapering) spectral density estimate.

    With span = round(dates[-1] - dates[0]) and L = min(max_lag, span) the
    autocovariances are g_0 = mean(e*e) and, for k = 1..L, the mean of
    e_i e_j over the pairs with dates[j] - dates[i] == k (zero when no pair
    has that lag); the estimate at frequency f is
    g_0 + 2 sum_{k=1..L} (1 - k/(L+1)) g_k cos(2 pi f k).

    The lag sums are accumulated one lag at a time with a lookup table over
    the (integer) day axis, so the cost is O(L n + |f| L) time and the memory
    is linear in n; no n-by-n array is formed.  n = 0 gives NaN and n = 1
    gives e[0]**2 at every frequency.
    """
    dates = np.asarray(dates)
    e = np.asarray(e, dtype=np.float64)
    freqs = np.atleast_1d(np.asarray(freqs, dtype=np.float64))

    n = dates.size
    if n == 0:
        return np.full(freqs.shape, np.nan)
    if n == 1:
        return np.full(freqs.shape, float(e[0] ** 2))

    d0 = int(dates[0])
    dlast = int(dates[-1])
    span = int(round(dlast - d0))
    L = int(min(int(max_lag), span))
    if L < 0:
        L = 0

    ee = e * e
    g0 = float(np.mean(ee))
    if L == 0:
        return np.full(freqs.shape, g0)

    sums = np.zeros(L + 1, dtype=np.float64)
    counts = np.zeros(L + 1, dtype=np.int64)

    dense = (span + 1) <= 4_000_000
    table = None
    if dense:
        table = np.full(span + 1, -1, dtype=np.int64)
        table[dates.astype(np.int64) - d0] = np.arange(n, dtype=np.int64)

    for k in range(1, L + 1):
        tgt = dates.astype(np.int64) + k
        if dense:
            inb = tgt <= dlast
            if not np.any(inb):
                continue
            pos = np.full(n, -1, dtype=np.int64)
            pos[inb] = table[tgt[inb] - d0]
            ok = pos >= 0
        else:
            pos = np.searchsorted(dates, tgt)
            ok = pos < n
            pos = np.where(ok, pos, 0)
            ok = ok & (dates[pos] == tgt)
        if not np.any(ok):
            continue
        counts[k] = int(np.count_nonzero(ok))
        sums[k] = float(np.sum(e[ok] * e[pos[ok]]))

    with np.errstate(invalid='ignore', divide='ignore'):
        gk = np.where(counts[1:] > 0, sums[1:] / np.maximum(counts[1:], 1), 0.0)
    ks = np.arange(1, L + 1, dtype=np.float64)
    weights = (1.0 - ks / (L + 1.0)) * gk

    out = np.empty(freqs.shape, dtype=np.float64)
    step = max(1, int(2_000_000 // L))
    for start in range(0, freqs.size, step):
        stop = min(start + step, freqs.size)
        block = freqs[start:stop]
        cosmat = np.cos(2.0 * np.pi * block[:, None] * ks[None, :])
        out[start:stop] = g0 + 2.0 * (cosmat @ weights)
    return out
