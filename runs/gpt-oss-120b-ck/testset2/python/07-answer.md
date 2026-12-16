<!-- profile=gpt-oss-120b-ck qid=7 ts=2026-12-16T15:12:00 -->
<!-- answer -->
import numpy as np

def window_starts(days: np.ndarray):
    """Select greedy start days satisfying overall and block count constraints.
    Returns a tuple of accepted starts.
    """
    days = np.asarray(days, dtype=np.int64)
    if days.size == 0:
        return ()
    accepted = []
    last_start = -np.inf
    for s in days:
        # overall window
        idx_start = np.searchsorted(days, s, side='left')
        idx_end = np.searchsorted(days, s + 180, side='left')
        if idx_end - idx_start < 90:
            continue
        ok = True
        for b in range(6):
            lo = s + 30 * b
            hi = s + 30 * (b + 1)
            i0 = np.searchsorted(days, lo, side='left')
            i1 = np.searchsorted(days, hi, side='left')
            if i1 - i0 < 10:
                ok = False
                break
        if ok and s >= last_start + 180:
            accepted.append(int(s))
            last_start = s
    return tuple(accepted)
