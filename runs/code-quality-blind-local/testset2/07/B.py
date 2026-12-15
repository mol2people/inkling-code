import numpy as np


def window_starts(days):
    """Return greedy accepted window starts.

    Each accepted start s is an observed day such that [s, s+180) holds at
    least 90 observed days and every [s+30b, s+30(b+1)) block holds >=10.
    Candidates are scanned in increasing order and accepted when at least
    180 days after the previously accepted start. Input `days` is sorted
    distinct and is not modified. O(n log n) time via searchsorted.
    """
    arr = np.asarray(days, dtype=np.int64)
    if arr.size == 0:
        return ()

    starts = []
    last = None  # last accepted start
    for s in arr:
        s = int(s)
        if last is not None and s - last < 180:
            continue
        i = np.searchsorted(arr, s, side='left')
        j = np.searchsorted(arr, s + 180, side='left')
        if j - i < 90:
            continue
        ok = True
        for b in range(6):
            a = s + 30 * b
            c = a + 30
            l = np.searchsorted(arr, a, side='left')
            r = np.searchsorted(arr, c, side='left')
            if r - l < 10:
                ok = False
                break
        if ok:
            starts.append(s)
            last = s
    return tuple(starts)
