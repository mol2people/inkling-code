<!-- profile=dsv41-flash-ck qid=10 wall=260 completion_tokens=380 rounds=3 execs=2 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:27:39Z -->

<!-- tool transcript (not submitted) -->
```
Read prompt. Set span and pos; for each row processed starts in order. Each circular block
[s, s+block) mod span was extracted in increasing rel order as a slice [s, min(s+block, span))
followed (when wrapping) by [0, s+block-span); block >= span selects [s, span) then [0, s).
Stopped accumulating once n values were reached and truncated to n.
Tested against a brute-force rel-sort implementation on 100 random irregular date sets,
specific wrapping example, block == span / > span, and input preservation.
```

<!-- answer -->
import numpy as np


def circular_block_draws(e, dates, block, starts):
    """Circular block draws from an aligned series on strictly increasing integer dates.

    Complexity: O(B n + processed starts * log n) time and O(B n) output memory.
    Wrapping blocks are ordered by increasing circular offset, not raw date order.
    """
    e = np.asarray(e, dtype=np.float64)
    dates = np.asarray(dates, dtype=np.int64)
    starts = np.asarray(starts, dtype=np.int64)
    n = e.size
    B = starts.shape[0]
    if n == 0:
        return np.empty((B, 0), dtype=np.float64)
    span = int(dates[-1] - dates[0] + 1)
    pos = dates - dates[0]
    block = int(block)
    out = np.empty((B, n), dtype=np.float64)
    for r in range(B):
        chunks = []
        total = 0
        for s in starts[r]:
            s = int(s) % span
            if block >= span:
                i0 = int(np.searchsorted(pos, s, side="left"))
                pieces = (e[i0:], e[:i0])
            else:
                end = s + block
                i0 = int(np.searchsorted(pos, s, side="left"))
                if end <= span:
                    i1 = int(np.searchsorted(pos, end, side="left"))
                    pieces = (e[i0:i1],)
                else:
                    cut = end - span
                    i1 = int(np.searchsorted(pos, cut, side="left"))
                    pieces = (e[i0:], e[:i1])
            v = np.concatenate(pieces) if len(pieces) > 1 else pieces[0]
            if v.size:
                chunks.append(v)
                total += v.size
                if total >= n:
                    break
        out[r] = np.concatenate(chunks)[:n]
    return out
