<!-- profile=llama33-70b-ck qid=7 ts=2026-12-16T00:34:22+01:00 -->
<!-- answer -->
import numpy as np


def window_starts(days):
    d = np.asarray(days)
    n = d.size
    if n == 0:
        return ()

    accepted = []
    last = None

    for i in range(n):
        s = int(d[i])
        if last is not None and s - last < 180:
            continue

        upper = int(np.searchsorted(d, s + 180, side="left"))
        if upper - i < 90:
            continue

        qualifies = True
        for b in range(6):
            lo = int(np.searchsorted(d, s + 30 * b, side="left"))
            hi = int(np.searchsorted(d, s + 30 * (b + 1), side="left"))
            if hi - lo < 10:
                qualifies = False
                break

        if qualifies:
            accepted.append(s)
            last = s

    return tuple(accepted)
