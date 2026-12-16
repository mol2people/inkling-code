<!-- profile=llama33-70b-ck qid=10 ts=2026-12-16T00:34:22+01:00 -->
<!-- answer -->
import numpy as np


def circular_block_draws(e, dates, block, starts):
    e_arr = np.asarray(e, dtype=np.float64)
    dates_arr = np.asarray(dates, dtype=np.int64)
    starts_arr = np.asarray(starts, dtype=np.int64)

    n = e_arr.size
    b_rows = starts_arr.shape[0]
    out = np.empty((b_rows, n), dtype=np.float64)

    pos = dates_arr - dates_arr[0]
    span = int(dates_arr[-1]) - int(dates_arr[0]) + 1
    block = int(block)

    for r in range(b_rows):
        chunks = []
        total = 0
        for s_raw in starts_arr[r]:
            if total >= n:
                break
            if block <= 0:
                continue

            s = int(s_raw) % span
            if block >= span:
                idx = int(np.searchsorted(pos, s, side="left"))
                segments = (e_arr[idx:], e_arr[:idx])
            else:
                end = s + block
                if end <= span:
                    lo = int(np.searchsorted(pos, s, side="left"))
                    hi = int(np.searchsorted(pos, end, side="left"))
                    segments = (e_arr[lo:hi],)
                else:
                    lo = int(np.searchsorted(pos, s, side="left"))
                    hi = int(np.searchsorted(pos, end - span, side="left"))
                    segments = (e_arr[lo:], e_arr[:hi])

            for seg in segments:
                if total >= n:
                    break
                if seg.size == 0:
                    continue
                need = n - total
                if seg.size > need:
                    seg = seg[:need]
                chunks.append(seg)
                total += seg.size

        if total > 0:
            out[r] = np.concatenate(chunks)

    return out
