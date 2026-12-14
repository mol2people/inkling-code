<!-- profile=glm53-flash-ck qid=7 wall=300 completion_tokens=450 rounds=1 execs=2 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:22:55Z -->

<!-- tool transcript (not submitted) -->
Candidates are the observed days in increasing order; window counts use searchsorted on the sorted day array ([s, s+180) needs >= 90 and each 30-day block >= 10). Greedy acceptance: skip candidates within 180 days of the previous accepted start, otherwise accept when the checks pass. Verified on dense days (0, 180), every-4th-day (empty), every-2nd-day (0, 180, 360, 540), a two-chunk calendar checked against a brute-force greedy reimplementation, boundary s - prev == 180, zero as a start, empty and unqualifying inputs.

<!-- answer -->
import numpy as np


def window_starts(days):
    """Greedy window starts over sorted distinct integer days. A start s must
    be an observed day; [s, s+180) must contain at least 90 observed days and
    each six 30-day block [s+30b, s+30(b+1)) at least 10. Candidates are
    scanned in increasing order and accepted when at least 180 days after the
    previously accepted start. O(n log n) via binary search counts."""
    d = np.rint(np.asarray(days, dtype=float)).astype(np.int64)
    n = d.size
    accepted = []
    prev = None
    for i in range(n):
        s = int(d[i])
        if prev is not None and s - prev < 180:
            continue
        lo = np.searchsorted(d, s, side='left')
        hi = np.searchsorted(d, s + 180, side='left')
        if hi - lo < 90:
            continue
        ok = True
        for b in range(6):
            blo = np.searchsorted(d, s + 30 * b, side='left')
            bhi = np.searchsorted(d, s + 30 * (b + 1), side='left')
            if bhi - blo < 10:
                ok = False
                break
        if ok:
            accepted.append(s)
            prev = s
    return tuple(accepted)
