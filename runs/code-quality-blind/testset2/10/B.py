import numpy as np

def circular_block_draws(e, dates, block, starts):
    e = np.asarray(e, dtype=float)
    dates = np.asarray(dates)
    starts = np.asarray(starts)
    n = e.shape[0]
    B = starts.shape[0]
    span = int(dates[-1] - dates[0]) + 1
    pos = (dates - dates[0]).astype(np.int64)
    block = int(block)
    s = np.mod(starts.astype(np.int64), span)                  # (B, ns)
    i0 = np.searchsorted(pos, s)                               # first observation at or after the start
    if block >= span:
        cnt = np.full(s.shape, n, dtype=np.int64)
    else:
        end = s + block
        cnt = (np.searchsorted(pos, np.minimum(end, span)) - i0
               + np.where(end > span, np.searchsorted(pos, end - span), 0))
        cnt = np.maximum(cnt, 0)
    cum = np.cumsum(cnt, axis=1)
    off = cum - cnt
    t = np.arange(n)
    out = np.empty((B, n))
    for r in range(B):
        j = np.searchsorted(cum[r], t, side='right')           # segment holding output position t
        idx = (i0[r, j] + t - off[r, j]) % n                   # circular order starting at i0
        out[r] = e[idx]
    return out