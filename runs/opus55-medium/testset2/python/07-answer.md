<!-- profile=opus55-medium qid=7 wall=28 completion_tokens=1000 rounds=3 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:48:37Z -->

<!-- tool transcript (not submitted) -->
Vectorized eligibility: searchsorted of s+30b (b=0..6) gives block counts and 180-day total for every observed s; greedy pass over eligible starts accepting s-last>=180. Tested vs brute-force O(n^2) reference on 200 random sparse day sets incl. negative days (all equal), plus full coverage, empty, too few, alternate-day boundary case exactly 90 / 15 per block.

<!-- answer -->
import numpy as np

def window_starts(days):
    d = np.asarray(days).reshape(-1).astype(np.int64)
    if d.size == 0:
        return ()
    bnd = d[:, None] + 30 * np.arange(7)[None, :]
    pos = np.searchsorted(d, bnd, side='left')          # (n, 7)
    blocks = np.diff(pos, axis=1)
    ok = (pos[:, 6] - pos[:, 0] >= 90) & np.all(blocks >= 10, axis=1)
    out = []
    last = None
    for s in d[ok]:
        if last is None or s - last >= 180:
            out.append(int(s))
            last = s
    return tuple(out)
