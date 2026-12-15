import numpy as np


def circular_block_draws(e, dates, block, starts):
    """Circular block draws over an aligned series.

    For each row of ``starts``, each start ``s`` selects observations whose
    circular offset ``rel = (pos - s) % span`` satisfies ``rel < block``,
    ordered by increasing ``rel``. Segments are concatenated and each row is
    truncated to the first ``n = len(e)`` values.

    Returns a float array of shape ``(B, n)``. Inputs are not modified.
    """
    e = np.asarray(e, dtype=np.float64)
    dates = np.asarray(dates, dtype=np.int64)
    starts = np.asarray(starts, dtype=np.int64)

    span = int(dates[-1] - dates[0]) + 1
    pos = dates - dates[0]
    n = e.shape[0]
    B = starts.shape[0]

    out = np.empty((B, n), dtype=np.float64)
    for r in range(B):
        segs = []
        for s in starts[r]:
            rel = (pos - s) % span
            idx = np.flatnonzero(rel < block)
            order = np.argsort(rel[idx], kind="stable")
            segs.append(e[idx[order]])
        cat = np.concatenate(segs) if segs else np.empty(0, dtype=np.float64)
        out[r, :n] = cat[:n]
    return out
