import numpy as np

def bt_spectrum(dates, e, freqs, max_lag):
    """Bartlett spectrum for strictly increasing integer-valued day `dates`,
    aligned series `e`, and nonempty `freqs` in cycles/day.
    """
    dates = np.asarray(dates)
    e = np.asarray(e, dtype=np.float64)
    freqs = np.asarray(freqs, dtype=np.float64)
    n = dates.shape[0]
    out_shape = freqs.shape
    if n == 0:
        return np.full(out_shape, np.nan, dtype=np.float64)
    if n == 1:
        return np.full(out_shape, e[0] * e[0], dtype=np.float64)
    span = int(round(dates[-1] - dates[0]))
    L = int(min(max_lag, span))
    if L < 0:
        L = 0
    g0 = float(np.mean(e * e))
    date_to_idx = {}
    for i in range(n):
        date_to_idx[int(dates[i])] = i
    g = np.zeros(L + 1, dtype=np.float64)
    g[0] = g0
    for k in range(1, L + 1):
        s = 0.0
        c = 0
        for i in range(n):
            j = date_to_idx.get(int(dates[i]) + k)
            if j is not None:
                s += e[i] * e[j]
                c += 1
        g[k] = s / c if c > 0 else 0.0
    if L == 0:
        return np.full(out_shape, g0, dtype=np.float64)
    k = np.arange(1, L + 1, dtype=np.float64)
    weights = (1.0 - k / (L + 1.0)) * g[1:]
    f = np.asarray(freqs).ravel()
    spectrum = g0 + 2.0 * np.sum(
        weights[None, :] * np.cos(2.0 * np.pi * f[:, None] * k[None, :]),
        axis=1,
    )
    return spectrum.reshape(out_shape)
