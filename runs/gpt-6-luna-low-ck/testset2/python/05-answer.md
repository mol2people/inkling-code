<!-- profile=gpt-6-luna-low-ck qid=5 ts=2026-12-15T13:31:42+01:00 -->
<!-- answer -->
import numpy as np

def bt_spectrum(dates, e, freqs, max_lag):
    dates = np.asarray(dates)
    e = np.asarray(e, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)
    n = dates.size
    if n == 0:
        return np.full(freqs.shape, np.nan, dtype=np.float64)
    g0 = np.mean(e * e)
    span = int(round(dates[-1] - dates[0]))
    L = min(int(max_lag), span)
    if n == 1 or L == 0:
        return np.full(freqs.shape, g0, dtype=np.float64)
    positions = {int(day): i for i, day in enumerate(dates)}
    gs = np.zeros(L, dtype=np.float64)
    for k in range(1, L + 1):
        products = []
        for i, day in enumerate(dates):
            j = positions.get(int(day) + k)
            if j is not None and j > i:
                products.append(e[i] * e[j])
        if products:
            gs[k - 1] = np.mean(products)
    lags = np.arange(1, L + 1, dtype=np.float64)
    weights = 1.0 - lags / (L + 1.0)
    angles = 2.0 * np.pi * freqs[:, None] * lags[None, :]
    return g0 + 2.0 * np.sum(weights[None, :] * gs[None, :] * np.cos(angles), axis=1)
