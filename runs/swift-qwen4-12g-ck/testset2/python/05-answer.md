<!-- profile=swift-qwen4-bench qid=5 wall=63.1s completion_tokens=3881 rounds=3 execs=2 checks=0 mode=agentic repl=yes check_tool=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T18:10:20 -->
<!-- tool transcript (not submitted) -->
```
--- round 1 thinking
We need to implement bt_spectrum(dates, e, freqs, max_lag).

Let me carefully parse:

- dates: strictly increasing integer-valued day vector (1D array of ints, presumably integers possibly float but integer-valued).
- e: aligned series (1D float array).
- freqs: nonempty frequencies in cycles/day.
- max_lag: integer.

span = round(dates[-1] - dates[0]). For n=1, span and L are 0, return e[0]**2 at every frequency. For n=0, return NaN at every frequency.

g0 = mean(e*e) = sum(e^2)/n.

For k=1..L, g_k = mean of e_i * e_j over pairs i<j with dates[j]-dates[i]==k, or 0 when no pair has that lag.

Since dates strictly increasing, pairs i<j with date difference k: for each i, find j such that dates[j] = dates[i]+k. Since dates strictly increasing and integer, for each k we can use searchsorted to find positions.

Efficient approach: for each lag k, pairs (i, j) with dates[j]-dates[i]==k. Use np.searchsorted(dates, dates[i]+k). Since strictly increasing, at most one j. We can vectorize: for all i, j_idx = searchsorted(dates, dates+k, side='left'); valid if j_idx < n and dates[j_idx]==dates[i]+k. Then g_k = sum(e[i]*e[j_idx] for valid i)/count.

n up to 6000, L=20, that's fine: 21 searchsorted calls on 6000 elements.

Alternatively, use bincount trick: since dates strictly increasing, the differences. Simple loop over k with searchsorted is fine.

Then compute spectrum: at each frequency f, S(f) = g0 + 2*sum_{k=1..L} (1 - k/(L+1)) * g_k * cos(2*pi*f*k).

Vectorize: freqs shape (m,), compute matrix cos(2*pi*outer(freqs, arange(1,L+1))) times coefficients. That's m x L, fine.

Edge cases:
- n=0: return array of NaN with shape freqs.shape (nonempty frequencies). "For n = 0 return NaN at every frequency". Return np.full(freqs.shape, np.nan).
- n=1: span = round(dates[-1]-dates[0]) = 0, L = min(max_lag, span) = 0. g0 = mean(e*e) = e[0]^2. "every frequency returns e[0]**2". With L=0, formula gives g0 = e[0]^2. Good.
- L = min(max_lag, span). max_lag presumably >=0. If max_lag negative? Probably not. If max_lag=0, L=0, spectrum = g0 at all freqs.

Preserve inputs: don't modify dates/e.

Rounding: round(dates[-1]-dates[0]) — dates integer-valued, so difference integer; round returns float. Use int(round(...))? np.round returns float; span used as integer for min. Fine: span = int(round(...)) maybe. Use Python round.

Mean for g_k: mean over pairs i<j with date difference exactly k. If count==0, g_k=0.

Compute e as np.asarray(e, dtype=float). dates as np.asarray(dates) — integer valued; could be float dtype? "integer-valued day vector" — convert to int64 perhaps via np.asarray(dates).astype? If float, .astype(np.int64) works if exactly integers. Better to keep as is but searchsorted works with float too. Use np.asarray(dates) and ensure numeric. For date difference == k, with integer-valued floats, equality with int k works. To be safe, convert: d = np.asarray(dates, dtype=np.float64)? Hmm, differences could be large but 6000 points fine. Let's just use np.asarray(dates, dtype=np.int64) if possible? The problem says integer-valued, so astype(np.int64) is safe. But preserving inputs—astype creates copy, fine.

Actually maybe dates could be given as list. np.asarray handles.

Implementation:

```python
def bt_spectrum(dates, e, freqs, max_lag):
    d = np.asarray(dates, dtype=np.int64)
    x = np.asarray(e, dtype=np.float64)
    f = np.asarray(freqs, dtype=np.float64)
    n = x.size
    if n == 0:
        return np.full(f.shape, np.nan)
    span = int(round(int(d[-1]) - int(d[0])))  # or round of float
    L = min(int(max_lag), span)
    g0 = float(np.mean(x*x))
    g = np.zeros(L+1)
    g[0] = g0
    if L > 0:
        for k in range(1, L+1):
            j = np.searchsorted(d, d + k)
            j = np.clip(j, 0, n-1)  # careful
            valid = (j < n) & (d[j] == d + k)
            cnt = int(np.count_nonzero(valid))
            if cnt:
                g[k] = float(np.sum(x[valid] * x[j[valid]]) / cnt)
    # spectrum
    kk = np.arange(1, L+
[round 1 thinking]
We need to implement bt_spectrum(dates, e, freqs, max_lag).

Let me carefully parse:

- dates: strictly increasing integer-valued day vector (1D array of ints, presumably integers possibly float but integer-valued).
- e: aligned series (1D float array).
- freqs: nonempty frequencies in cycles/day.
- max_lag: integer.

span = round(dates[-1] - dates[0]). For n=1, span and L are 0, return e[0]**2 at every frequency. For n=0, return NaN at every frequency.

g0 = mean(e*e) = sum(e^2)/n.

For k=1..L, g_k = mean of e_i * e_j over pairs i<j with dates[j]-dates[i]==k, or 0 when no pair has that lag.

Since dates strictly increasing, pairs i<j with date difference k: for each i, find j such that dates[j] = dates[i]+k. Since dates strictly increasing and integer, for each k we can use searchsorted to find positions.

Efficient approach: for each lag k, pairs (i, j) with dates[j]-dates[i]==k. Use np.searchsorted(dates, dates[i]+k). Since strictly increasing, at most one j. We can vectorize: for all i, j_idx = searchsorted(dates, dates+k, side='left'); valid if j_idx < n and dates[j_idx]==dates[i]+k. Then g_k = sum(e[i]*e[j_idx] for valid i)/count.

n up to 6000, L=20, that's fine: 21 searchsorted calls on 6000 elements.

Alternatively, use bincount trick: since dates strictly increasing, the differences. Simple loop over k with searchsorted is fine.

Then compute spectrum: at each frequency f, S(f) = g0 + 2*sum_{k=1..L} (1 - k/(L+1)) * g_k * cos(2*pi*f*k).

Vectorize: freqs shape (m,), compute matrix cos(2*pi*outer(freqs, arange(1,L+1))) times coefficients. That's m x L, fine.

Edge cases:
- n=0: return array of NaN with shape freqs.shape (nonempty frequencies). "For n = 0 return NaN at every frequency". Return np.full(freqs.shape, np.nan).
- n=1: span = round(dates[-1]-dates[0]) = 0, L = min(max_lag, span) = 0. g0 = mean(e*e) = e[0]^2. "every frequency returns e[0]**2". With L=0, formula gives g0 = e[0]^2. Good.
- L = min(max_lag, span). max_lag presumably >=0. If max_lag negative? Probably not. If max_lag=0, L=0, spectrum = g0 at all freqs.

Preserve inputs: don't modify dates/e.

Rounding: round(dates[-1]-dates[0]) — dates integer-valued, so difference integer; round returns float. Use int(round(...))? np.round returns float; span used as integer for min. Fine: span = int(round(...)) maybe. Use Python round.

Mean for g_k: mean over pairs i<j with date difference exactly k. If count==0, g_k=0.

Compute e as np.asarray(e, dtype=float). dates as np.asarray(dates) — integer valued; could be float dtype? "integer-valued day vector" — convert to int64 perhaps via np.asarray(dates).astype? If float, .astype(np.int64) works if exactly integers. Better to keep as is but searchsorted works with float too. Use np.asarray(dates) and ensure numeric. For date difference == k, with integer-valued floats, equality with int k works. To be safe, convert: d = np.asarray(dates, dtype=np.float64)? Hmm, differences could be large but 6000 points fine. Let's just use np.asarray(dates, dtype=np.int64) if possible? The problem says integer-valued, so astype(np.int64) is safe. But preserving inputs—astype creates copy, fine.

Actually maybe dates could be given as list. np.asarray handles.

Implementation:

```python
def bt_spectrum(dates, e, freqs, max_lag):
    d = np.asarray(dates, dtype=np.int64)
    x = np.asarray(e, dtype=np.float64)
    f = np.asarray(freqs, dtype=np.float64)
    n = x.size
    if n == 0:
        return np.full(f.shape, np.nan)
    span = int(round(int(d[-1]) - int(d[0])))  # or round of float
    L = min(int(max_lag), span)
    g0 = float(np.mean(x*x))
    g = np.zeros(L+1)
    g[0] = g0
    if L > 0:
        for k in range(1, L+1):
            j = np.searchsorted(d, d + k)
            j = np.clip(j, 0, n-1)  # careful
            valid = (j < n) & (d[j] == d + k)
            cnt = int(np.count_nonzero(valid))
            if cnt:
                g[k] = float(np.sum(x[valid] * x[j[valid]]) / cnt)
    # spectrum
    kk = np.arange(1, L+
>>> import numpy as np

def bt_spectrum(dates, e, freqs, max_lag):
    d = np.asarray(dates, dtype=np.int64)
    x = np.asarray(e, dtype=np.float64)
    f = np.asarray(freqs, dtype=np.float64)
    n = x.size
    if n == 0:
        return np.full(f.shape, np.nan, dtype=np.float64)
    span = int(round(float(d[-1] - d[0])))
    L = min(int(max_lag), span)
    g = np.zeros(L + 1, dtype=np.float64)
    g[0] = float(np.mean(x * x))
    for k in range(1, L + 1):
        j = np.searchsorted(d, d + k)
        j = np.clip(j, 0, n - 1)
        valid = (j < n) & (d[j] == d + k)
        cnt = int(np.count_nonzero(valid))
        if cnt:
            g[k] = float(np.dot(x[valid], x[j[valid]]) / cnt)
    kk = np.arange(1, L + 1)
    w = (1.0 - kk / (L + 1.0)) * g[1:]
    out = g[0] + 2.0 * (np.cos(2.0 * np.pi * np.outer(f, kk)) @ w)
    return out

# brute force reference
def brute(dates, e, freqs, max_lag):
    d = np.asarray(dates); x = np.asarray(e, float); f = np.asarray(freqs, float)
    n = len(x)
    if n == 0: return np.full(len(f), np.nan)
    span = int(round(d[-1]-d[0])); L = min(max_lag, span)
    g0 = np.mean(x*x)
    g = [g0]
    for k in range(1, L+1):
        prods = [x[i]*x[j] for i in range(n) for j in range(i+1, n) if d[j]-d[i]==k]
        g.append(np.mean(prods) if prods else 0.0)
    res = []
    for ff in f:
        s = g[0] + 2*sum((1-k/(L+1))*g[k]*np.cos(2*np.pi*ff*k) for k in range(1, L+1))
        res.append(s)
    return np.array(res)

rng = np.random.default_rng(0)
for trial in range(200):
    n = rng.integers(0, 60)
    dates = np.sort(rng.choice(np.arange(0, 200), size=n, replace=False)) if n else np.array([], dtype=int)
    e = rng.standard_normal(n)
    freqs = rng.uniform(-0.5, 0.5, size=rng.integers(1, 5))
    ml = rng.integers(0, 30)
    a = bt_spectrum(dates, e, freqs, ml)
    b = brute(dates, e, freqs, ml)
    if not np.allclose(a, b, equal_nan=True):
        print("FAIL", n, dates[:5], ml); print(a, b); break
else:
    print("all random tests pass")

# edge cases
print(bt_spectrum([], [], [0.5], 3))
print(bt_spectrum([7], [2.5], [0.0, 0.3], 5))
print(bt_spectrum([0,1,2], [1.,-2.,3.], [0.25], 5))
all random tests pass
[nan]
[6.25 6.25]
[2.66666667]


[system: 9 of 10 assistant turns left; 47 of 900 s budget used]
--- round 2 thinking
Check last example manually: dates [0,1,2], e [1,-2,3], freqs [0.25], max_lag 5. span=2, L=2. g0=(1+4+9)/3=14/3≈4.6667. g1: pairs diff 1: (0,1):1*-2=-2; (1,2):-2*3=-6 => mean -4. g2: pair (0,2): 1*3=3 => 3. w1=(1-1/3)*(-4)=-8/3; w2=(1-2/3)*3=1. cos(2π*0.25*1)=cos(π/2)=0; cos(2π*0.25*2)=cos(π)=-1. out=14/3 + 2*(0*(-8/3) + (-1)*1) = 14/3 - 2 = 8/3 ≈ 2.6667. ✓.

Performance test with n=6000, L=20. Quick timing. Then submit.
[round 2 thinking]
Check last example manually: dates [0,1,2], e [1,-2,3], freqs [0.25], max_lag 5. span=2, L=2. g0=(1+4+9)/3=14/3≈4.6667. g1: pairs diff 1: (0,1):1*-2=-2; (1,2):-2*3=-6 => mean -4. g2: pair (0,2): 1*3=3 => 3. w1=(1-1/3)*(-4)=-8/3; w2=(1-2/3)*3=1. cos(2π*0.25*1)=cos(π/2)=0; cos(2π*0.25*2)=cos(π)=-1. out=14/3 + 2*(0*(-8/3) + (-1)*1) = 14/3 - 2 = 8/3 ≈ 2.6667. ✓.

Performance test with n=6000, L=20. Quick timing. Then submit.
>>> import time
rng = np.random.default_rng(1)
dates = np.arange(6000)
e = rng.standard_normal(6000)
freqs = rng.uniform(0, 0.5, size=5000)
t0 = time.time()
out = bt_spectrum(dates, e, freqs, 20)
print("time:", time.time()-t0, "out shape:", out.shape, "finite:", np.all(np.isfinite(out)))
time: 0.002401113510131836 out shape: (5000,) finite: True


[system: 8 of 10 assistant turns left; 55 of 900 s budget used]
--- round 3 thinking
Fast (2.4 ms). Submit final code.
[round 3 thinking]
Fast (2.4 ms). Submit final code.
```
<!-- answer -->
import numpy as np


def bt_spectrum(dates, e, freqs, max_lag):
    """Bartlett spectrum of a strictly increasing integer-valued day vector.

    g0 = mean(e^2); g_k = mean of e_i e_j over pairs i<j with date lag k
    (0 if no such pair); spectrum(f) = g0 + 2 sum_{k=1..L} (1 - k/(L+1)) g_k
    cos(2 pi f k), with L = min(max_lag, span). No n-by-n array is allocated:
    each lag is located via one vectorized searchsorted, giving O(n L + m L)
    work with O(m L) memory for the cosine matrix. Inputs are preserved.
    """
    d = np.asarray(dates, dtype=np.int64)
    x = np.asarray(e, dtype=np.float64)
    f = np.asarray(freqs, dtype=np.float64)
    n = x.size
    if n == 0:
        return np.full(f.shape, np.nan, dtype=np.float64)
    span = int(round(float(d[-1] - d[0])))
    L = min(int(max_lag), span)
    g = np.zeros(L + 1, dtype=np.float64)
    g[0] = float(np.mean(x * x))
    for k in range(1, L + 1):
        # partner index for lag k (strictly increasing dates => unique)
        j = np.clip(np.searchsorted(d, d + k), 0, n - 1)
        valid = (j < n) & (d[j] == d + k)
        cnt = int(np.count_nonzero(valid))
        if cnt:
            g[k] = float(np.dot(x[valid], x[j[valid]]) / cnt)
    kk = np.arange(1, L + 1)
    w = (1.0 - kk / (L + 1.0)) * g[1:]
    return g[0] + 2.0 * (np.cos(2.0 * np.pi * np.outer(f, kk)) @ w)