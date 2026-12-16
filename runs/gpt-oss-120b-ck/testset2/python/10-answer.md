<!-- profile=gpt-oss-120b-ck qid=10 ts=2026-12-16T15:15:00 -->
<!-- answer -->
import numpy as np

def circular_block_draws(e: np.ndarray, dates: np.ndarray, block: int, starts: np.ndarray):
    """Concatenate circular blocks of observations for each start row.
    Returns (B, n) array where n = len(e).
    """
    e = np.asarray(e, dtype=np.float64)
    dates = np.asarray(dates, dtype=np.int64)
    starts = np.asarray(starts, dtype=np.int64)
    n = e.shape[0]
    span = dates[-1] - dates[0] + 1
    pos = dates - dates[0]
    B, s = starts.shape
    out = np.empty((B, n), dtype=np.float64)
    for r in range(B):
        collected = []
        for st in starts[r]:
            rel = (pos - st) % span
            mask = rel < block
            idx = np.nonzero(mask)[0]
            if idx.size:
                order = np.argsort(rel[mask])
                collected.extend(e[idx[order]].tolist())
            if len(collected) >= n:
                break
        out[r, :] = np.array(collected[:n], dtype=np.float64)
    return out
