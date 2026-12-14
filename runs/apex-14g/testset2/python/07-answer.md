<!-- profile=inkling-pi qid=7 wall=60.8s completion_tokens=3560 rounds=3 execs=2 mode=agentic repl=yes max_tokens=16384 temperature=1.0 ts=2026-12-14T06:01:55 -->
<!-- tool transcript (not submitted) -->
```
>>> import numpy as np

def window_starts(days):
    days = np.asarray(days, dtype=np.int64)
    n = days.shape[0]
    if n == 0:
        return ()
    res = []
    last = None
    for i in range(n):
        s = int(days[i])
        hi = s + 180
        wc = int(np.searchsorted(days, hi, side='left')) - i
        if wc < 90:
            continue
        ok = True
        for b in range(6):
            lo = s + 30*b
            hi2 = s + 30*(b+1)
            c = int(np.searchsorted(days, hi2, side='left')) - int(np.searchsorted(days, lo, side='left'))
            if c < 10:
                ok = False
                break
        if not ok:
            continue
        if last is not None and s - last < 180:
            continue
        res.append(s)
        last = s
    return tuple(res)

tests = [
    (list(range(0, 100)), ()),
    (list(range(0, 180)), (0,)),  # exactly 180 days, all blocks: block b has 30 >=10, window 180>=90
    (list(range(0, 200)), (0,)),
    (list(range(170, 350)), (170,)),
    ([], ()),
    ([0], ()),
    (list(range(0, 540)), (0, 180, 360)),
]
for days, expected in tests:
    got = window_starts(days)
    print(days[:5], '... n=', len(days), 'got', got, 'expected', expected)
    assert got == expected, (got, expected)

[0, 1, 2, 3, 4] ... n= 100 got () expected ()
[0, 1, 2, 3, 4] ... n= 180 got (0,) expected (0,)
[0, 1, 2, 3, 4] ... n= 200 got (0,) expected (0,)
[170, 171, 172, 173, 174] ... n= 180 got (170,) expected (170,)
[] ... n= 0 got () expected ()
[0] ... n= 1 got () expected ()
[0, 1, 2, 3, 4] ... n= 540 got (0, 180, 360) expected (0, 180, 360)

>>> import random

def brute(days):
    days = list(days)
    n = len(days)
    res = []
    last = None
    for i in range(n):
        s = days[i]
        win = [d for d in days if s <= d < s + 180]
        if len(win) < 90:
            continue
        ok = True
        for b in range(6):
            cnt = sum(1 for d in days if s + 30*b <= d < s + 30*(b+1))
            if cnt < 10:
                ok = False
                break
        if not ok:
            continue
        if last is not None and s - last < 180:
            continue
        res.append(s)
        last = s
    return tuple(res)

random.seed(1)
for trial in range(200):
    n = random.randint(1, 200)
    # generate sorted distinct days in [0, maybe 600]
    pool = list(range(0, random.randint(50, 650)))
    days = sorted(random.sample(pool, min(n, len(pool))))
    assert window_starts(days) == brute(days), days
print('random tests passed')

random tests passed

```
<!-- answer -->
import numpy as np


def window_starts(days):
    """Return the greedily chosen window starts for sorted distinct integer days.

    A candidate start s (an observed day) is kept when [s, s+180) contains at
    least 90 observed days and each of the six 30-day blocks contains at least
    10; candidates are scanned in increasing order and accepted only when they
    are at least 180 days after the previously accepted start.

    Complexity: O(n log n) time (one binary search per block check), O(1)
    extra working space besides the output tuple.
    """
    days = np.asarray(days, dtype=np.int64)
    n = days.shape[0]
    result = []
    last = None
    for i in range(n):
        s = int(days[i])
        window_count = int(np.searchsorted(days, s + 180, side='left')) - i
        if window_count < 90:
            continue
        ok = True
        for b in range(6):
            lo = s + 30 * b
            hi = s + 30 * (b + 1)
            cnt = int(np.searchsorted(days, hi, side='left')) - int(np.searchsorted(days, lo, side='left'))
            if cnt < 10:
                ok = False
                break
        if not ok:
            continue
        if last is not None and s - last < 180:
            continue
        result.append(s)
        last = s
    return tuple(result)
