import numpy as np


def circular_block_draws(e, dates, block, starts):
    e = np.asarray(e, dtype=np.float64)
    dates = np.asarray(dates, dtype=np.int64)
    starts = np.asarray(starts, dtype=np.int64)
    n = e.size
    span = int(dates[-1] - dates[0]) + 1
    pos = dates - dates[0]
    block = int(block)
    B = starts.shape[0]
    out = np.empty((B, n), dtype=np.float64)
    for r in range(B):
        segments = []
        for s in starts[r]:
            rel = (pos - int(s)) % span
            idx = np.flatnonzero(rel < block)
            idx = idx[np.argsort(rel[idx], kind="stable")]
            segments.append(e[idx])
        out[r] = np.concatenate(segments)[:n]
    return out
