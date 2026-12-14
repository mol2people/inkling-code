import numpy as np

def window_starts(days):
    days = np.asarray(days, dtype=np.int64)
    n = days.shape[0]
    if n == 0:
        return ()
    edges = days[:, None] + 30 * np.arange(7, dtype=np.int64)       # block edges for every candidate start
    idx = np.searchsorted(days, edges)                              # (n, 7); idx[:, 0] is the start itself
    counts = np.diff(idx, axis=1)
    good = (counts >= 10).all(axis=1) & (idx[:, 6] - idx[:, 0] >= 90)
    starts = []
    last = None
    for s in days[good]:
        if last is None or s - last >= 180:
            starts.append(int(s))
            last = s
    return tuple(starts)