<!-- profile=gpt-6-luna-low-ck qid=7 ts=2026-12-15T13:31:42+01:00 -->
<!-- answer -->
import numpy as np

def window_starts(days):
    days = np.asarray(days)
    n = days.size
    if n == 0:
        return ()
    starts = np.searchsorted(days, days + 180, side='left')
    total = starts - np.arange(n)
    qualifies = total >= 90
    for b in range(6):
        left = np.searchsorted(days, days + 30 * b, side='left')
        right = np.searchsorted(days, days + 30 * (b + 1), side='left')
        qualifies &= (right - left) >= 10
    chosen = []
    next_day = None
    for i, day in enumerate(days):
        if qualifies[i] and (next_day is None or day >= next_day):
            chosen.append(int(day))
            next_day = day + 180
    return tuple(chosen)
