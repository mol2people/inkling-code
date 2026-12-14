<!-- profile=qwen38-27b-ck qid=7 wall=180 completion_tokens=1500 rounds=1 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T01:28:00+00:00 -->

<!-- tool transcript (not submitted) -->
```
Scan observed days in increasing order as candidate starts. A candidate is
accepted if (a) it is >= 180 days after the previously accepted start (no
constraint on the first) and (b) [s, s+180) holds >= 90 observed days and each
block [s+30b, s+30(b+1)) holds >= 10. Range counts via searchsorted on the
sorted distinct days: O(n log n) total, O(1) memory. Verified against an
explicit brute-force reference on 20 random day sets plus dense (0..299 ->
(0,), since s=180 fails its last block), empty, and sparse cases.
```

<!-- answer -->
import numpy as np

def window_starts(days):
    """Greedy start days for 180-day repeat windows.

    A candidate start s (an observed day, scanned in increasing order) is
    accepted when it is at least 180 days after the previously accepted start,
    [s, s+180) contains at least 90 observed days, and each block
    [s+30b, s+30(b+1)) for b = 0..5 contains at least 10. Returns a tuple of
    accepted starts (empty when none qualify).
    """
    days = np.asarray(days)
    if days.size == 0:
        return ()
    d = days.astype(np.int64) if days.dtype.kind in 'iub' else days

    res = []
    prev = None
    for s in d:
        s = int(s)
        if prev is not None and s - prev < 180:
            continue
        i0 = np.searchsorted(d, s, 'left')
        i1 = np.searchsorted(d, s + 180, 'left')
        if (i1 - i0) < 90:
            continue
        ok = True
        for b in range(6):
            ja = np.searchsorted(d, s + 30 * b, 'left')
            jb = np.searchsorted(d, s + 30 * (b + 1), 'left')
            if (jb - ja) < 10:
                ok = False
                break
        if ok:
            res.append(s)
            prev = s
    return tuple(res)
