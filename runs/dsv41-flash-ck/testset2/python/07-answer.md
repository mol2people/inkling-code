<!-- profile=dsv41-flash-ck qid=7 wall=185 completion_tokens=290 rounds=2 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:26:33Z -->

<!-- tool transcript (not submitted) -->
```
Read prompt. Scanned observed days in increasing order, skipped candidates within 180 days of
the last accepted start, and used searchsorted counts for [s, s+180) and each of the six
30-day blocks. Accepted starts with total >= 90 and every block >= 10, returning a tuple.
Verified against a brute-force reference on 50 random day sets, empty input, start 0,
a failing block, and input preservation.
```

<!-- answer -->
import numpy as np


def window_starts(days):
    """Greedy observed starts whose [s, s+180) window has >=90 days and >=10 per block.

    Complexity: O(n log n) time and O(n) memory; zero is handled as an ordinary start.
    """
    d = np.asarray(days, dtype=np.int64)
    n = d.size
    if n == 0:
        return ()
    starts = []
    prev = None
    for s in d:
        s = int(s)
        if prev is not None and s - prev < 180:
            continue
        lo = int(np.searchsorted(d, s, side="left"))
        hi = int(np.searchsorted(d, s + 180, side="left"))
        if hi - lo < 90:
            continue
        ok = True
        for b in range(6):
            i0 = int(np.searchsorted(d, s + 30 * b, side="left"))
            i1 = int(np.searchsorted(d, s + 30 * (b + 1), side="left"))
            if i1 - i0 < 10:
                ok = False
                break
        if ok:
            starts.append(s)
            prev = s
    return tuple(starts)
