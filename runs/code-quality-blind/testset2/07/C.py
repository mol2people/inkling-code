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