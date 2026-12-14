<!-- profile=inkling-pi qid=2 wall=131.9s completion_tokens=6393 rounds=5 execs=4 mode=agentic max_tokens=16384 temperature=1.0 ts=2026-12-14T03:38:39 -->
<!-- tool transcript (not submitted) -->
```
$ python3 - <<'PY'
import numpy as np
dt=np.array([1.0,2.0,0.0,np.nan,3.0])
dq=np.array([10.0,20.0,5.0,1.0,np.inf])
mask=np.isfinite(dt)&np.isfinite(dq)&(dt>0)
print(mask)
s=float(np.sum(dt[mask]*dq[mask])/np.sum(dt[mask]**2))
print(s)
PY
[ True  True False False False]
10.0

$ cat > /tmp/rate_test.py <<'PY'
import numpy as np

def rate(dq, dt):
    dq = np.asarray(dq, dtype=float)
    dt = np.asarray(dt, dtype=float)
    mask = np.isfinite(dt) & np.isfinite(dq) & (dt > 0.0)
    if not np.any(mask):
        return np.nan
    x = dt[mask]
    y = dq[mask]
    denom = np.sum(x * x)
    if denom == 0.0 or not np.isfinite(denom):
        return np.nan
    numerator = np.sum(x * y)
    if not np.isfinite(numerator):
        return np.nan
    return float(numerator / denom)

for dq, dt in [
    ([10, 20, 5], [1, 2, 0]),
    ([10, 20, 100], [1, 2, 3]),
    ([np.nan, 1, 2], [1, 2, np.inf]),
    ([1, 2, 3], [np.inf, 1, 0]),
    ([], []),
]:
    print(dq, dt, rate(dq, dt))
PY
python3 /tmp/rate_test.py
[10, 20, 5] [1, 2, 0] 10.0
[10, 20, 100] [1, 2, 3] 25.0
[nan, 1, 2] [1, 2, inf] 0.5
[1, 2, 3] [inf, 1, 0] 2.0
[] [] nan

$ python3 - <<'PY'
import numpy as np
def rate(dq, dt):
    dq = np.asarray(dq, dtype=float)
    dt = np.asarray(dt, dtype=float)
    mask = np.isfinite(dt) & np.isfinite(dq) & (dt > 0.0)
    if not mask.any():
        return float('nan')
    x=dt[mask]; y=dq[mask]
    denom=float(np.dot(x,x))
    if not np.isfinite(denom) or denom == 0.0:
        return float('nan')
    numerator=float(np.dot(x,y))
    if not np.isfinite(numerator):
        return float('nan')
    return numerator/denom
for args in [
  ([10, 20, 30], [1, 2, 3]),
  ([0, 1, 2], [-1, 0, 1]),
  ([10, 20, 30], [np.pi, 0.0, np.nan]),
]:
    print(args, '->', rate(*args))
print(rate([], []))
print(rate([4.0], [1.0]))
print(rate([5.0], [0.5]))
PY
([10, 20, 30], [1, 2, 3]) -> 10.0
([0, 1, 2], [-1, 0, 1]) -> 2.0
([10, 20, 30], [3.141592653589793, 0.0, nan]) -> 3.1830988618379066
nan
4.0
10.0

$ python3 - <<'PY'
import numpy as np

def rate(dq, dt):
    dq = np.asarray(dq, dtype=float).ravel()
    dt = np.asarray(dt, dtype=float).ravel()
    numerator = 0.0
    denominator = 0.0
    n = 0
    for x, y in zip(dt, dq):
        if np.isfinite(x) and np.isfinite(y) and x > 0.0:
            numerator += x * y
            denominator += x * x
            n += 1
    if n == 0 or not np.isfinite(denominator) or denominator == 0.0 or not np.isfinite(numerator):
        return float('nan')
    return numerator / denominator

print(rate([0.,1.,2.],[-1.,0.,1.]))
print(rate([10,20,30],[1,2,3]))
print(rate([1,2],[np.nan,np.inf]))
print(rate([], []))
PY
2.0
10.0
nan
nan

```
<!-- answer -->
import numpy as np


def rate(dq, dt):
    """Zero-intercept least-squares slope of dq on dt.

    Finite pairs with dt > 0 are used; otherwise return NaN. Runs in O(n) time
    and O(1) extra space beyond the input; results use double precision.
    """
    dq = np.asarray(dq, dtype=float).ravel()
    dt = np.asarray(dt, dtype=float).ravel()
    numerator = 0.0
    denominator = 0.0
    survived = 0
    for time, change in zip(dt, dq):
        if np.isfinite(time) and np.isfinite(change) and time > 0.0:
            numerator += time * change
            denominator += time * time
            survived += 1
    if survived == 0 or not np.isfinite(denominator) or denominator == 0.0 or not np.isfinite(numerator):
        return float("nan")
    return numerator / denominator