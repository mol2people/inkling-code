<!-- profile=gpt-6-luna-low-ck qid=10 ts=2026-12-15T13:31:42+01:00 -->
<!-- answer -->
import numpy as np

def circular_block_draws(e, dates, block, starts):
    e = np.asarray(e, dtype=np.float64)
    dates = np.asarray(dates)
    starts = np.asarray(starts)
    B = starts.shape[0]
    n = e.size
    span = int(dates[-1] - dates[0] + 1)
    pos = dates - dates[0]
    out = np.empty((B, n), dtype=np.float64)
    for r in range(B):
        pieces = []
        for start in starts[r]:
            rel = (pos - start) % span
            idx = np.flatnonzero(rel < block)
            idx = idx[np.argsort(rel[idx], kind='stable')]
            pieces.append(e[idx])
        out[r] = np.concatenate(pieces)[:n]
    return out
