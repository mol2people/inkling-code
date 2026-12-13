import numpy as np


def window_starts(days):
    d = np.asarray(days, dtype=np.int64)
    if d.size == 0:
        return ()
    edges = d[:, None] + 30 * np.arange(7, dtype=np.int64)[None, :]
    pos = np.searchsorted(d, edges.reshape(-1), side="left").reshape(-1, 7)
    cap = np.diff(pos, axis=1)
    ok = np.all(cap >= 10, axis=1) & (cap.sum(axis=1) >= 90)
    eligible = d[ok]
    if eligible.size == 0:
        return ()
    chosen = [int(eligible[0])]
    last = chosen[0]
    for s in eligible[1:]:
        if s >= last + 180:
            chosen.append(int(s))
            last = int(s)
    return tuple(chosen)
