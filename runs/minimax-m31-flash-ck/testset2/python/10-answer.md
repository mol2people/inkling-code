<!-- profile=minimax-m31-flash-ck qid=10 ts=2026-12-16T00:52:49+01:00 -->
<!-- answer -->
import numpy as np


def circular_block_draws(e, dates, block, starts):
    """Circular moving-block bootstrap draws.

    With span = dates[-1] - dates[0] + 1 and pos = dates - dates[0], the
    observations whose circular offset rel = (pos - s) mod span is below
    ``block`` are selected for a start s, ordered by increasing rel and
    concatenated over the starts of a row; each row is truncated to the first
    n values.

    Because the day vector is increasing, the circular order is a rotation of
    the date order, so each segment is two contiguous slices found by binary
    search.  Cost is O(B s log n + B n) time and O(B n) memory.
    """
    e = np.asarray(e, dtype=np.float64)
    dates = np.asarray(dates, dtype=np.int64)
    starts = np.asarray(starts)

    n = e.size
    B, s_cnt = starts.shape
    d0 = int(dates[0])
    span = int(dates[-1]) - d0 + 1
    out = np.empty((B, n), dtype=np.float64)

    cache = {}

    def segment(key):
        seg = cache.get(key)
        if seg is None:
            sm = key % span
            i1 = int(np.searchsorted(dates, d0 + sm, side='left'))
            i2 = int(np.searchsorted(dates, d0 + sm + block, side='left'))
            hi2 = min(i1, int(np.searchsorted(dates, d0 + sm + block - span, side='left')))
            seg = np.concatenate((e[i1:i2], e[0:hi2]))
            cache[key] = seg
        return seg

    for r in range(B):
        parts = []
        total = 0
        for sv in starts[r]:
            seg = segment(int(sv))
            parts.append(seg)
            total += seg.size
            if total >= n:
                break
        row = np.concatenate(parts) if parts else np.empty(0, dtype=np.float64)
        out[r, :] = row[:n]
    return out
