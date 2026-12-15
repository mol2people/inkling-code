import numpy as np

def circular_block_draws(e, dates, block, starts):
    e_arr = np.asarray(e, dtype=np.float64)
    dates_arr = np.asarray(dates)
    starts_arr = np.asarray(starts, dtype=np.int64)
    if e_arr.ndim != 1 or dates_arr.ndim != 1 or dates_arr.size != e_arr.size or e_arr.size == 0:
        raise ValueError("e and dates must be valid aligned non-empty 1D arrays")
    if starts_arr.ndim != 2:
        raise ValueError("starts must be a 2D matrix")
    n = e_arr.size
    span = int(dates_arr[-1] - dates_arr[0] + 1)
    pos = dates_arr.astype(np.int64) - int(dates_arr[0])
    out = np.empty((starts_arr.shape[0], n), dtype=np.float64)
    for r in range(starts_arr.shape[0]):
        pieces = []
        total = 0
        for s in starts_arr[r]:
            rel = (pos - int(s)) % span
            idx = np.nonzero(rel < block)[0]
            if idx.size == 0:
                continue
            idx = idx[np.argsort(rel[idx], kind="stable")]
            need = n - total
            if idx.size > need:
                idx = idx[:need]
            pieces.append(e_arr[idx])
            total += idx.size
            if total == n:
                break
        row = np.concatenate(pieces) if pieces else np.empty(0, dtype=np.float64)
        if row.size < n:
            padded = np.full(n, np.nan, dtype=np.float64)
            padded[:row.size] = row
            out[r] = padded
        else:
            out[r] = row[:n]
    return out
