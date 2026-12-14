<!-- profile=inkling-pi qid=5 wall=94.8s completion_tokens=5666 rounds=3 execs=2 mode=agentic repl=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T05:59:23 -->
<!-- tool transcript (not submitted) -->
```
>>> import numpy as np

def bt_spectrum(dates, e, freqs, max_lag):
    dates = np.asarray(dates)
    e = np.asarray(e, dtype=float)
    freqs = np.asarray(freqs, dtype=float).reshape(-1)
    n = dates.shape[0]
    m = freqs.shape[0]
    if n == 0:
        return np.full(m, np.nan)
    span = int(round(dates[-1] - dates[0]))
    L = int(min(max_lag, span))
    g0 = float(np.mean(e * e))
    if L < 1:
        return np.full(m, g0)
    idx_of_date = {}
    for i in range(n):
        idx_of_date[dates[i]] = i
    g = np.zeros(L)
    for k in range(1, L + 1):
        s = 0.0
        c = 0
        for i in range(n):
            j = idx_of_date.get(dates[i] + k)
            if j is not None:
                s += e[i] * e[j]
                c += 1
        g[k - 1] = s / c if c > 0 else 0.0
    ks = np.arange(1, L + 1, dtype=float)
    weights = (1.0 - ks / (L + 1.0)) * g
    cos = np.cos(2.0 * np.pi * np.outer(freqs, ks))
    out = g0 + 2.0 * (cos @ weights)
    return out

def brute(dates, e, freqs, max_lag):
    dates = np.asarray(dates); e = np.asarray(e, float); freqs = np.asarray(freqs, float).reshape(-1)
    n = dates.shape[0]
    if n == 0:
        return np.full(freqs.shape[0], np.nan)
    span = int(round(dates[-1] - dates[0]))
    L = int(min(max_lag, span))
    g0 = np.mean(e*e)
    g = np.zeros(max(L,0))
    counts = np.zeros(max(L,0))
    for i in range(n):
        for j in range(i+1, n):
            lag = dates[j] - dates[i]
            if 1 <= lag <= L:
                g[lag-1] += e[i]*e[j]
                counts[lag-1] += 1
    g = np.where(counts>0, g/np.where(counts>0, counts, 1), 0.0)
    out = np.full(freqs.shape[0], g0)
    for k in range(1, L+1):
        out = out + 2.0 * (1 - k/(L+1)) * g[k-1] * np.cos(2*np.pi*freqs*k)
    return out

rng = np.random.default_rng(0)
for trial in range(5):
    n = rng.integers(2, 300)
    dates = np.sort(rng.integers(0, 900, size=n))
    # need distinct
    dates = np.unique(dates)
    n = len(dates)
    e = rng.normal(size=n)
    f = rng.normal(size=rng.integers(1, 6))
    ml = int(rng.integers(0, 50))
    got = bt_spectrum(dates, e, f, ml)
    exp = brute(dates, e, f, ml)
    print(trial, n, ml, np.allclose(got, exp, atol=1e-10, rtol=1e-10), np.max(np.abs(got-exp)))

0 227 29 True 5.773159728050814e-15
1 67 25 True 1.7319479184152442e-14
2 131 28 True 1.7763568394002505e-14
3 3 43 True 0.0
4 252 47 True 1.1102230246251565e-15

>>> print(bt_spectrum(np.array([],dtype=int), np.array([],dtype=float), np.array([0.1,0.5,1.0]), 10))
print(bt_spectrum(np.array([5]), np.array([3.0]), np.array([0.1,0.5]), 10))
print(bt_spectrum(np.array([0,2,4]), np.array([1.0,2.0,3.0]), np.array([0.25]), 0))  # L=0 -> mean e^2
print(bt_spectrum(np.array([0,3,6]), np.array([1.0,2.0,3.0]), np.array([0.25]), -5))  # negative max_lag
print(bt_spectrum(np.array([0,3,6]), np.array([1.0,2.0,3.0]), np.array([0.25]), 20))

[nan nan nan]
[9. 9.]
[4.66666667]
[4.66666667]
[3.80952381]

```
<!-- answer -->
import numpy as np


def bt_spectrum(dates, e, freqs, max_lag):
    """Bartlett spectrum.

    dates: strictly increasing integer-valued day vector (n,)
    e: aligned series (n,)
    freqs: nonempty array of frequencies in cycles/day
    max_lag: requested maximum lag

    Returns an array with value g0 + 2*sum_k (1 - k/(L+1))*g_k*cos(2*pi*f*k)
    at each frequency, where g0 is mean(e*e) and g_k is the mean of e_i*e_j
    over pairs with dates[j]-dates[i] == k (0 when no pair has that lag).
    """
    dates = np.asarray(dates)
    e = np.asarray(e, dtype=float)
    freqs = np.asarray(freqs, dtype=float).reshape(-1)
    n = dates.shape[0]
    m = freqs.shape[0]
    if n == 0:
        return np.full(m, np.nan)
    span = int(round(dates[-1] - dates[0]))
    L = int(min(max_lag, span))
    g0 = float(np.mean(e * e))
    if L < 1:
        # n == 1 or max_lag <= 0: every frequency returns g0 (== e[0]**2 for n == 1)
        return np.full(m, g0)
    idx_of_date = {}
    for i in range(n):
        idx_of_date[dates[i]] = i
    g = np.zeros(L)
    for k in range(1, L + 1):
        s = 0.0
        c = 0
        for i in range(n):
            j = idx_of_date.get(dates[i] + k)
            if j is not None:
                s += e[i] * e[j]
                c += 1
        g[k - 1] = s / c if c > 0 else 0.0
    ks = np.arange(1, L + 1, dtype=float)
    weights = (1.0 - ks / (L + 1.0)) * g
    cos = np.cos(2.0 * np.pi * np.outer(freqs, ks))
    return g0 + 2.0 * (cos @ weights)
