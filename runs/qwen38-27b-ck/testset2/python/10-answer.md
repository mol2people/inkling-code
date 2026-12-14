<!-- profile=qwen38-27b-ck qid=10 wall=300 completion_tokens=2200 rounds=2 execs=5 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T02:06:00+00:00 -->

<!-- tool transcript (not submitted) -->
```
span = dates[-1]-dates[0]+1, pos = dates-dates[0]. For each start st, the
observations in increasing circular offset rel=(pos-st) mod span are exactly
the date-sorted indices rotated to begin at the first date >= st (i in [j0,n)
then [0,j0), j0 = searchsorted(pos, st)); rel is monotone along that rotation,
so masking rel < block and reading e in that order yields the segment ordered
by increasing rel (handles blocks wrapping past the last date). Each row
concatenates its segments in start order and is truncated to the first n
values. Verified vs a brute-force sorted-by-rel reference on 30 random cases
plus hand-computed partial/wrap and double-wrap cases; timed at 200x50x10000
(~0.3 s). (An earlier "mismatch" was my own test generating non-increasing
dates.)
```

<!-- answer -->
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
