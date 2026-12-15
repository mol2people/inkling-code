import numpy as np


def circular_block_draws(e, dates, block, starts):
    """Draw each start block circularly by offset and return the first e.shape[0] values.

    Uses double precision. Costs O(rows*starts*N log N) due to sorting selected
    circular offsets, where N is the number of aligned observations.
    """
    e = np.asarray(e, dtype=np.float64)
    dates = np.asarray(dates, dtype=np.int64)
    starts = np.asarray(starts)
    if e.ndim != 1 or dates.ndim != 1 or starts.ndim != 2:
        raise ValueError("expected 1-D e/dates and 2-D starts")
    if e.shape[0] != dates.shape[0]:
        raise ValueError("e and dates must have matching length")

    pos = dates - dates[0]
    span = int(dates[-1] - dates[0] + 1)
    n = e.shape[0]
    out = np.empty((starts.shape[0], n), dtype=np.float64)

    for r in range(starts.shape[0]):
        parts = []
        for start in starts[r]:
            s = int(start)
            rel = (pos - s) % span
            idx = np.nonzero(rel < block)[0]
            if idx.size:
                idx = idx[np.argsort(rel[idx], kind="stable")]
                parts.append(e[idx])
        row = np.concatenate(parts) if parts else np.empty(0, dtype=np.float64)
        if row.size < n:
            raise ValueError("row concatenates to fewer than n values")
        out[r, :] = row[:n]
    return out
