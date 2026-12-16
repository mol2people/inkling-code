<!-- profile=gemma4-26b-a4b-ck qid=10 ts=2026-12-16T00:52:08+0100 -->
<!-- answer -->
import numpy as np


def circular_block_draws(e, dates, block, starts):
    e_arr = np.asarray(e, dtype=np.float64)
    if e_arr.ndim != 1:
        e_arr = e_arr.ravel()
    dates_arr = np.asarray(dates, dtype=np.int64)
    starts_arr = np.asarray(starts, dtype=np.int64)
    if starts_arr.ndim == 1:
        starts_arr = starts_arr.reshape(1, -1)
    n = e_arr.shape[0]
    B = starts_arr.shape[0]
    if n == 0:
        return np.empty((B, 0), dtype=np.float64)
    span = int(dates_arr[-1]) - int(dates_arr[0]) + 1
    pos = dates_arr - dates_arr[0]
    block = int(block)
    out = np.empty((B, n), dtype=np.float64)
    for r in range(B):
        collected = []
        count = 0
        for st in starts_arr[r]:
            s0 = int(st) % span
            lo = int(np.searchsorted(pos, s0, side="left"))
            hi = int(np.searchsorted(pos, s0 + block, side="left"))
            if hi > lo:
                collected.append(e_arr[lo:hi])
                count += hi - lo
                if count >= n:
                    break
            if block > span - s0:
                wrap_upper = min(s0, s0 + block - span)
                if wrap_upper > 0:
                    hi2 = int(np.searchsorted(pos, wrap_upper, side="left"))
                    if hi2 > 0:
                        collected.append(e_arr[:hi2])
                        count += hi2
                        if count >= n:
                            break
        if collected:
            row = np.concatenate(collected)
        else:
            row = np.empty(0, dtype=np.float64)
        out[r] = row[:n]
    return out
