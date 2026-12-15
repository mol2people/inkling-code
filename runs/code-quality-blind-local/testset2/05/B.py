import numpy as np

def bt_spectrum(dates, e, freqs, max_lag):
    """Bartlett spectrum at the requested frequencies.

    dates: strictly increasing integer-valued day vector (length n).
    e: aligned series (length n). freqs: nonempty frequencies in cycles/day.
    max_lag: upper bound on the lag window. Returns a numpy array with the
    value at each frequency (NaN for every frequency when n == 0).

    Complexity: O(n * L) time and O(n + m) memory (dict + one lag table +
    the output), never an n by n array. g0 is returned second term outside
    the lag loop regardless, and the cosine is evaluated out-of-loop, so the
    cost is linear in the number of requested frequencies times L.
    """
    dates = np.asarray(dates)
    e = np.asarray(e, dtype=float)
    freqs = np.asarray(freqs, dtype=float)
    if dates.size == 0:
        return np.full(freqs.shape, np.nan, dtype=float)

    span = int(round(float(dates[-1]) - float(dates[0])))
    L = max(0, min(int(max_lag), span))

    g0 = float(np.mean(e * e))
    g = np.zeros(L + 1, dtype=float)
    if L > 0:
        idx = {d: i for i, d in enumerate(dates)}
        for k in range(1, L + 1):
            s = 0.0
            c = 0
            for i, d in enumerate(dates):
                j = idx.get(d + k)
                if j is not None:
                    s += e[i] * e[j]
                    c += 1
            if c:
                g[k] = s / c

    out = np.full(freqs.shape, g0, dtype=float)
    for k in range(1, L + 1):
        if g[k] == 0.0:
            continue
        out = out + 2.0 * (1.0 - k / (L + 1.0)) * g[k] * np.cos(2.0 * np.pi * freqs * k)
    return out
