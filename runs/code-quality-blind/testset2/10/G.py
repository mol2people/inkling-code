import numpy as np

def circular_block_draws(e, dates, block, starts):
    """Circular block draws of a series.

    For span = dates[-1] - dates[0] + 1 and pos = dates - dates[0], each row r
    processes starts[r] in order; for a start s the selected observations are
    those with circular offset rel = (pos - s) mod span < block, ordered by
    increasing rel (which may wrap past the last date), and the segments are
    concatenated and truncated to the first n values. Returns a float array of
    shape (B, n); each row is guaranteed to concatenate to at least n values.
    """
    e = np.asarray(e, dtype=np.float64)
    dates = np.asarray(dates, dtype=np.int64)
    starts = np.asarray(starts, dtype=np.int64)
    n = e.size
    span = dates[-1] - dates[0] + 1
    pos = dates - dates[0]
    B, s = starts.shape
    out = np.empty((B, n), dtype=np.float64)
    for r in range(B):
        parts = []
        for st in starts[r]:
            j0 = np.searchsorted(pos, st)
            circ = np.concatenate((np.arange(j0, n), np.arange(0, j0)))
            rel = (pos[circ] - st) % span
            parts.append(e[circ[rel < block]])
        out[r] = np.concatenate(parts)[:n]
    return out