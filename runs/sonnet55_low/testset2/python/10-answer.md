<!-- profile=sonnet55_low qid=10 wall=15 completion_tokens=1100 rounds=1 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:40:32Z -->

<!-- tool transcript (not submitted) -->
Per start s (mod span): i0 = first obs with pos>=s, count of obs with rel<block via searchsorted (handles wrap); the circular-order segment is obs (i0+k) mod n, k<count. Rows built via cumulative segment counts + searchsorted over output positions (loop over B rows only). Compared with a literal rel/argsort reference on 400 random cases (random dates offsets, blocks up to > span, negative and large starts): identical.

<!-- answer -->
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
