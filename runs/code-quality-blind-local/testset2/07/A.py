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
