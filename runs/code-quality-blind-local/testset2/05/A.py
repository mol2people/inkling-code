import numpy as np


def bt_spectrum(dates, e, freqs, max_lag):
    """Bartlett (modified) spectrum at `freqs`.

    dates: strictly increasing integer-valued day vector; e: aligned series;
    freqs: cycles/day; max_lag: maximum lag. Returns g0 + 2*sum_{k=1..L}
    (1 - k/(L+1))*g_k*cos(2*pi*f*k), where L = min(max_lag, span), span =
    span of days, g0 = mean(e^2) and g_k = mean of e_i*e_j over pairs
    (i<j) with dates[j]-dates[i] == k (0 if no such pair). n=0 -> NaN; n=1 -> e[0]^2.

    Complexity O(n*L + n) with O(n) memory (no n-by-n array); all arithmetic in
    float64. Inputs are not modified.
    """
    dates = np.asarray(dates)
    e = np.asarray(e, dtype=float)
    freqs = np.asarray(freqs, dtype=float)
    n = dates.shape[0]
    if n == 0:
        return np.full(freqs.shape, np.nan)
    if n == 1:
        return np.full(freqs.shape, e[0] * e[0])
    days = np.rint(dates).astype(np.int64)
    span = int(days[-1] - days[0])
    L = min(int(max_lag), span)
    g0 = float(np.dot(e, e) / n)
    if L < 1:
        return np.full(freqs.shape, g0)
    by_day = {}
    for i, d in enumerate(days):
        by_day[int(d)] = i
    out = np.full(freqs.shape, g0, dtype=float)
    two_pi = 2.0 * np.pi
    for k in range(1, L + 1):
        s = 0.0
        c = 0
        for i in range(n):
            j = by_day.get(int(days[i]) + k)
            if j is not None:
                # dates[j] = dates[i] + k > dates[i], so j > i (dates ascending)
                s += e[i] * e[j]
                c += 1
        if c == 0:
            continue
        gk = s / c
        out = out + 2.0 * (1.0 - k / (L + 1.0)) * gk * np.cos(two_pi * freqs * k)
    return out
