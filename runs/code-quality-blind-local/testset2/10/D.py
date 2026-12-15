import numpy as np

def circular_block_draws(e, dates, block, starts):
    """Return circular block selections, truncated to len(e) values.

    For each start, select observations whose offset rel=(pos-s)%span is below block and order them by increasing rel; rows are concatenated in starts order and truncated to len(e).
    """
    d = np.asarray(dates)
    e_arr = np.asarray(e, dtype=np.float64)
    n = int(e_arr.shape[0])
    span = int(d[-1] - d[0] + 1)
    pos = d - d[0]
    starts = np.asarray(starts)
    B = int(starts.shape[0])
    out = np.empty((B, n), dtype=np.float64)
    for r in range(B):
        segs = []
        for s in starts[r]:
            rel = (pos - int(s)) % span
            idx = np.nonzero(rel < block)[0]
            if idx.size:
                order = np.argsort(rel[idx])
                segs.append(e_arr[idx[order]])
        row = np.concatenate(segs, axis=0) if segs else np.empty(0, dtype=np.float64)
        out[r, :] = row[:n]
    return out
