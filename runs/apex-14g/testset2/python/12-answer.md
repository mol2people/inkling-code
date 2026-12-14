<!-- profile=inkling-pi qid=12 wall=153.2s completion_tokens=8567 rounds=6 execs=5 mode=agentic repl=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T06:21:46 -->
<!-- tool transcript (not submitted) -->
```
>>> import numpy as np
from math import nan

def supplier_weight(dates, s, e):
    dates = np.asarray(dates)
    s = np.asarray(s, dtype=float)
    e = np.asarray(e, dtype=float)
    n = min(len(dates), len(s), len(e))
    dates = dates[:n]
    s = s[:n]
    e = e[:n]
    mask = np.isfinite(s) & np.isfinite(e)
    n_keep = int(mask.sum())
    if n_keep < 6:
        return float(np.nan)
    kd = dates[mask]
    ks = s[mask]
    ke = e[mask]
    dt = kd[1:] - kd[:-1]
    ds = (ks[1:] - ks[:-1])
    de = (ke[1:] - ke[:-1])
    valid = (dt >= 1) & (dt <= 3)
    if int(valid.sum()) < 5:
        return float(np.nan)
    dt = dt[valid].astype(float)
    scale = np.sqrt(dt)
    ds = ds[valid] / scale
    de = de[valid] / scale
    dp = de - ds
    m = len(dp)
    denom = np.var(dp, ddof=1)
    if not np.isfinite(denom) or denom <= 1e-10:
        return float(np.nan)
    num = np.dot(de - de.mean(), dp - dp.mean()) / (m - 1)
    if not np.isfinite(num):
        return float(np.nan)
    val = num / denom
    if not np.isfinite(val):
        return float(np.nan)
    return float(np.clip(val, 0.0, 1.0))

# tests
dates = np.array([0,1,2,3,4,5,6])
s = np.array([0,1,2,3,4,5,6], dtype=float)
e = np.array([0,0.5,1,1.5,2,2.5,3], dtype=float)
print(supplier_weight(dates, s, e))
# constant gaps, de constant -> denom 0? check
print(supplier_weight([0,1,2,3,4,5,6], [0,1,2,3,4,5,6], [0,1,2,3,4,5,6]))
# masked
print(supplier_weight([0,1,2,3,4,5,6], [np.nan,1,2,3,4,5,6], [np.nan,0.5,1,1.5,2,2.5,3]))
# fewer gaps selected
print(supplier_weight([0,1,3,4,6,8,9], [0.,1.,2.,3.,4.,5.,6.], [0.,1.,2.,3.,4.,5.,6.]))
print(supplier_weight([0,1,2,3,4,5,6,10,11,12,13,14], np.arange(12.), np.arange(12.)))
nan
nan
nan
nan
nan

>>> def supplier_weight(dates, s, e):
    dates = np.asarray(dates)
    s = np.asarray(s, dtype=float)
    e = np.asarray(e, dtype=float)
    n = min(len(dates), len(s), len(e))
    dates = dates[:n]; s = s[:n]; e = e[:n]
    mask = np.isfinite(s) & np.isfinite(e)
    if mask.sum() < 6:
        return float(np.nan)
    kd = dates[mask]; ks = s[mask]; ke = e[mask]
    dt = kd[1:] - kd[:-1]
    ds = ks[1:] - ks[:-1]
    de = ke[1:] - ke[:-1]
    valid = (dt >= 1) & (dt <= 3)
    if valid.sum() < 5:
        return float(np.nan)
    dt = dt[valid].astype(float)
    scale = np.sqrt(dt)
    ds = ds[valid] / scale
    de = de[valid] / scale
    dp = de - ds
    m = len(dp)
    denom = np.var(dp, ddof=1)
    if not np.isfinite(denom) or denom <= 1e-10:
        return float(np.nan)
    num = np.dot(de - de.mean(), dp - dp.mean()) / (m - 1)
    if not np.isfinite(num):
        return float(np.nan)
    val = num / denom
    if not np.isfinite(val):
        return float(np.nan)
    return float(np.clip(val, 0.0, 1.0))

dates = np.array([0,1,2,3,4,5,6], dtype=float)
s = np.array([0.0,1.0,2.5,5.0,9.0,10.0,11.0])
e = np.array([0.0,0.2,0.9,1.7,3.2,3.9,4.3])
print(supplier_weight(dates, s, e))
# manual
kd = dates
dt = np.diff(kd)
ds = np.diff(s)/np.sqrt(dt)
de = np.diff(e)/np.sqrt(dt)
dp = de - ds
denom = np.var(dp, ddof=1)
num = np.dot(de - de.mean(), dp - dp.mean())/(5)  # n=6 gaps, ddof=1
print(dt, ds, de, dp, denom, num, num/denom)
print(np.clip(num/denom,0,1))
# test seed
rng = np.random.default_rng(1)
dates = np.sort(rng.choice([0,1,2,3,4,5,6,7,8,9,10], 40, replace=False)).astype(float)
s = rng.normal(size=40).cumsum()
e = rng.normal(size=40).cumsum()
print(supplier_weight(dates, s, e))

0.0
[1. 1. 1. 1. 1. 1.] [1.  1.5 2.5 4.  1.  1. ] [0.2 0.7 0.8 1.5 0.7 0.4] [-0.8 -0.8 -1.7 -2.5 -0.3 -0.6] 0.6776666666666665 -0.29566666666666674 -0.4363010329562225
0.0

[stderr]
Traceback (most recent call last):
  File "/Users/bulat/Documents/inkling-code/repl_worker.py", line 37, in run
    exec(compile(ast.Module(body=head, type_ignores=[]),
  File "<repl>", line 50, in <module>
  File "numpy/random/_generator.pyx", line 925, in numpy.random._generator.Generator.choice
ValueError: Cannot take a larger sample than population when replace is False

[error raised]
>>> dates = np.array([0,1,2,3,4,5,6], dtype=float)
s = np.array([0.0,1.0,2.5,5.0,9.0,10.0,11.0])
e = np.array([0.0,0.2,0.9,1.7,3.2,3.9,4.3])
print(supplier_weight(dates, s, e))
print('manual=', np.clip((-0.29566666666666674/0.6776666666666665),0,1))
# random with no NaN
rng = np.random.default_rng(2)
n = 30
dates = np.arange(n)  # contiguous
for i in range(10):
    s = rng.normal(size=n).cumsum()
    e = rng.normal(size=n).cumsum()
    print(supplier_weight(dates, s, e))

0.0
manual= 0.0
0.47268693653069344
0.5376649372153544
0.4875177316474254
0.58915224421846
0.6161956900444024
0.4947534417913943
0.5490095350608375
0.43252331503007585
0.5612609068476027
0.6231718084829627

>>> # dt=2/3 case
dates = np.array([0,2,4,7,10,12,15], dtype=float)
s = np.array([0.0,0.7,1.2,1.8,3.4,4.1,5.7])
e = np.array([0.0,0.3,1.1,1.4,2.6,3.1,4.7])
print(supplier_weight(dates, s, e))
# manual
dt = np.diff(dates)
valid = (dt>=1)&(dt<=3)
print(dt, valid)
dsv = np.diff(s)[valid]/np.sqrt(dt[valid])
dev = np.diff(e)[valid]/np.sqrt(dt[valid])
dp = dev - dsv
denom = np.var(dp, ddof=1)
num = np.dot(dev-dev.mean(), dp-dp.mean())/(valid.sum()-1)
print(denom, num, num/denom)
# sparse with NaN
dates2 = np.array([0,1,2,3,4,5,6], dtype=float)
s2 = np.array([0.0,1.0,np.nan,3.0,4.0,5.0,np.nan])
e2 = np.array([0.0,0.5,2.0,np.nan,2.0,2.5,3.0])
print(supplier_weight(dates2, s2, e2))
# kept points = zeros? dates idx 0,1,2(s nan),4(e finite? e4=2 finite),5,6(s nan) -> idx 0,1,4,5 = 4 only -> NaN
print('kept', np.isfinite(s2) & np.isfinite(e2))
# sparse gaps 1..3 valid, start at 0:
print(supplier_weight([0,1,3,4,7,9,12], [0.,0.5,1.2,2.1,3.0,4.4,6.0], [0.,1.0,1.2,2.5,3.2,4.5,5.9]))

0.7273688085723433
[2. 2. 3. 3. 2. 3.] [ True  True  True  True  True  True]
0.033006746155728114 0.02400807762614173 0.7273688085723433
nan
kept [ True  True False False  True  True False]
1.0

>>> orig = [1,2,3,4,5,6,7]
s = [0,1,2,3,4,5,6]
e = [0,0.5,1,1.5,2,2.5,3]
before_s=list(s); before_e=list(e); before_d=list(orig)
print(supplier_weight(orig, s, e))
print(s, e, orig)
# Make sure it does not modify rng array input
dt_arr = np.array([0,1,2,3,4,5,6])
s_arr = np.array([0.,1.,2.,3.,4.,5.,6.])
e_arr = np.array([0.,0.5,1.,1.5,2.,2.5,3.])
for arr in (dt_arr, s_arr, e_arr): print(arr.dtype)
# check no inputs changed by copy
print(dt_arr, s_arr, e_arr)

nan
[0, 1, 2, 3, 4, 5, 6] [0, 0.5, 1, 1.5, 2, 2.5, 3] [1, 2, 3, 4, 5, 6, 7]
int64
float64
float64
[0 1 2 3 4 5 6] [0. 1. 2. 3. 4. 5. 6.] [0.  0.5 1.  1.5 2.  2.5 3. ]

```
<!-- answer -->
import numpy as np


def supplier_weight(dates, s, e):
    """Return the supplier noise-ratio weight in [0, 1], or NaN.

    The three vectors are aligned to their common length. Only indices with
    finite s and e are kept (at least 6 points). Consecutive kept-date gaps in
    [1, 3] are used (at least 5 gaps). The result is the clipped ratio of the
    ddof=1 covariance of de and dp to the ddof=1 variance of dp.
    """
    dates = np.asarray(dates)
    s = np.asarray(s, dtype=np.float64)
    e = np.asarray(e, dtype=np.float64)
    n = min(len(dates), len(s), len(e))
    dates = dates[:n]
    s = s[:n]
    e = e[:n]

    mask = np.isfinite(s) & np.isfinite(e)
    if int(mask.sum()) < 6:
        return float(np.nan)

    kd = dates[mask]
    ks = s[mask]
    ke = e[mask]
    dt = kd[1:] - kd[:-1]
    delta_s = ks[1:] - ks[:-1]
    delta_e = ke[1:] - ke[:-1]

    valid = (dt >= 1) & (dt <= 3)
    if int(valid.sum()) < 5:
        return float(np.nan)

    dt = dt[valid].astype(np.float64)
    scale = np.sqrt(dt)
    ds = delta_s[valid] / scale
    de = delta_e[valid] / scale
    dp = de - ds
    m = dp.size

    denom = np.var(dp, ddof=1)
    if not np.isfinite(denom) or denom <= 1e-10:
        return float(np.nan)

    num = np.dot(de - de.mean(), dp - dp.mean()) / (m - 1)
    if not np.isfinite(num):
        return float(np.nan)

    val = num / denom
    if not np.isfinite(val):
        return float(np.nan)

    return float(np.clip(val, 0.0, 1.0))
