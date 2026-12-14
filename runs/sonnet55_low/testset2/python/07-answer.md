<!-- profile=sonnet55_low qid=7 wall=15 completion_tokens=600 rounds=2 execs=2 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:39:56Z -->

<!-- tool transcript (not submitted) -->
Vectorised: searchsorted of start+30b edges gives block and window counts for all candidates; greedy scan over qualifying starts with the 180-day rule. Compared with a brute-force set-based reference on 300 random/dense day sets (first test script had a sampling bug, fixed in the script not the solution). Empty input and zero start ok.

<!-- answer -->
import numpy as np

def window_starts(days):
    days = np.asarray(days, dtype=np.int64)
    n = days.shape[0]
    if n == 0:
        return ()
    edges = days[:, None] + 30 * np.arange(7, dtype=np.int64)       # block edges for every candidate start
    idx = np.searchsorted(days, edges)                              # (n, 7); idx[:, 0] is the start itself
    counts = np.diff(idx, axis=1)
    good = (counts >= 10).all(axis=1) & (idx[:, 6] - idx[:, 0] >= 90)
    starts = []
    last = None
    for s in days[good]:
        if last is None or s - last >= 180:
            starts.append(int(s))
            last = s
    return tuple(starts)
