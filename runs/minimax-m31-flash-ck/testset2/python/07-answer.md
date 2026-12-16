<!-- profile=minimax-m31-flash-ck qid=7 ts=2026-12-16T00:52:49+01:00 -->
<!-- answer -->
import numpy as np


def window_starts(days):
    """Greedy selection of 180-day observation windows.

    A candidate start must be an observed day; the window [s, s+180) must hold
    at least 90 observed days and each of the six 30-day blocks
    [s+30b, s+30(b+1)) must hold at least 10.  Candidates are scanned in
    increasing order and a qualifying start is accepted when it is at least
    180 days after the previously accepted start; an empty tuple is returned
    when none qualifies.

    Counts come from binary searches on the sorted day vector, so the cost is
    O(n log n) time and O(n) memory.
    """
    d = np.unique(np.asarray(days, dtype=np.int64))
    n = d.size
    if n == 0:
        return ()

    idx = np.arange(n)
    window = np.searchsorted(d, d + 180) - idx
    blocks_ok = np.ones(n, dtype=bool)
    for b in range(6):
        lo = np.searchsorted(d, d + 30 * b)
        hi = np.searchsorted(d, d + 30 * (b + 1))
        blocks_ok &= (hi - lo) >= 10
    ok = (window >= 90) & blocks_ok

    starts = []
    last = None
    for i in range(n):
        if not ok[i]:
            continue
        s = int(d[i])
        if last is None or s - last >= 180:
            starts.append(s)
            last = s
    return tuple(starts)
