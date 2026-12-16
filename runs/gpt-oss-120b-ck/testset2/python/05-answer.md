<!-- profile=gpt-oss-120b-ck qid=5 ts=2026-12-16T15:10:00 -->
<!-- answer -->
import numpy as np

def bt_spectrum(dates, e, freqs, max_lag):
    """Bartlett's estimate of spectral density.
    dates: increasing integer days, e: aligned series, freqs: cycles/day.
    """
    dates = np.asarray(dates, dtype=np.int64)
    e = np.asarray(e, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)
    n = dates.size
    if n == 0:
        return np.full_like(freqs, np.nan, dtype=np.float64)
    if n == 1:
        return np.full_like(freqs, e[0] ** 2, dtype=np.float64)
    span = int(round(dates[-1] - dates[0]))
    L = int(min(max_lag, span))
    g = np.empty(L + 1, dtype=np.float64)
    g[0] = np.mean(e * e)
    # map date to index for quick lookup
    date_to_idx = {d: i for i, d in enumerate(dates)}
    for k in range(1, L + 1):
        sum_prod = 0.0
        cnt = 0
        for i, di in enumerate(dates):
            dj = di + k
            j = date_to_idx.get(dj)
            if j is not None and j > i:
                sum_prod += e[i] * e[j]
                cnt += 1
        g[k] = sum_prod / cnt if cnt > 0 else 0.0
    ks = np.arange(1, L + 1, dtype=np.float64)
    weights = (1.0 - ks / (L + 1.0)) * g[1:]
    cos_mat = np.cos(2.0 * np.pi * np.outer(freqs, ks))
    return g[0] + 2.0 * np.dot(cos_mat, weights)
