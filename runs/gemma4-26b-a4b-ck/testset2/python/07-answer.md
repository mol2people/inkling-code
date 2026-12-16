<!-- profile=gemma4-26b-a4b-ck qid=7 ts=2026-12-16T00:00:00Z -->
<!-- answer -->
import numpy as np

def window_starts(days):
    n = len(days)
    if n == 0:
        return ()
    starts = []
    last_accepted = -200 
    for i, s in enumerate(days):
        if i > 0 and s < last_accepted + 180:
            continue
        count_total = np.searchsorted(days, s + 180, side='left') - np.searchsorted(days, s, side='left')
        if count_total < 90:
            continue
        all_blocks_ok = True
        for b in range(6):
            block_start = s + 30 * b
            block_end = s + 30 * (b + 1)
            count_block = np.searchsorted(days, block_end, side='left') - np.searchsorted(days, block_start, side='left')
            if count_block < 10:
                all_blocks_ok = False
                break
        if all_blocks_ok:
            starts.append(s)
            last_accepted = s
    return tuple(starts)
