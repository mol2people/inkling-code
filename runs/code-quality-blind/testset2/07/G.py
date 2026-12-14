import numpy as np

def window_starts(days):
    d = np.asarray(days).reshape(-1).astype(np.int64)
    if d.size == 0:
        return ()
    bnd = d[:, None] + 30 * np.arange(7)[None, :]
    pos = np.searchsorted(d, bnd, side='left')          # (n, 7)
    blocks = np.diff(pos, axis=1)
    ok = (pos[:, 6] - pos[:, 0] >= 90) & np.all(blocks >= 10, axis=1)
    out = []
    last = None
    for s in d[ok]:
        if last is None or s - last >= 180:
            out.append(int(s))
            last = s
    return tuple(out)