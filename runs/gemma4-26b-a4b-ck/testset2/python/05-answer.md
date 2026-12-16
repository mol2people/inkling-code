<!-- profile=gemma4-26b-a4b-ck qid=5 ts=2026-12-16T00:00:00Z -->
<!-- answer -->
import numpy as np

def bt_spectrum(dates, e, freqs, max_lag):
    n = len(dates)
    if n == 0:
        return np.full(len(freqs), np.nan)
    if n == 1:
        return np.full(len(freqs), e[0]**2)
    span = int(round(dates[-1] - dates[0]))
    L = min(max_lag, span)
    g0 = np.mean(e**2)
    gk = np.zeros(L + 1)
    for k in range(1, L + 1):
        pair_products = []
        for i in range(n):
            target = dates[i] + k
            idx = np.searchsorted(dates, target)
            if idx < n and dates[idx] == target:
                pair_products.append(e[i] * e[idx])
        if pair_products:
            gk[k] = np.mean(pair_products)
    res = []
    for f in freqs:
        s_f = g0
        for k in range(1, L + 1):
            s_f += 2 * (1 - k / (L + 1)) * gk[k] * np.cos(2 * np.pi * f * k)
        res.append(s_f)
    return np.array(res)
