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