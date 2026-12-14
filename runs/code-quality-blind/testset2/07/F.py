import numpy as np


def window_starts(days):
    """Greedy window starts over sorted distinct integer days. A start s must
    be an observed day; [s, s+180) must contain at least 90 observed days and
    each six 30-day block [s+30b, s+30(b+1)) at least 10. Candidates are
    scanned in increasing order and accepted when at least 180 days after the
    previously accepted start. O(n log n) via binary search counts."""
    d = np.rint(np.asarray(days, dtype=float)).astype(np.int64)
    n = d.size
    accepted = []
    prev = None
    for i in range(n):
        s = int(d[i])
        if prev is not None and s - prev < 180:
            continue
        lo = np.searchsorted(d, s, side='left')
        hi = np.searchsorted(d, s + 180, side='left')
        if hi - lo < 90:
            continue
        ok = True
        for b in range(6):
            blo = np.searchsorted(d, s + 30 * b, side='left')
            bhi = np.searchsorted(d, s + 30 * (b + 1), side='left')
            if bhi - blo < 10:
                ok = False
                break
        if ok:
            accepted.append(s)
            prev = s
    return tuple(accepted)