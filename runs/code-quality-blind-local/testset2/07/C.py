import numpy as np

def window_starts(days):
    """Greedy valid window starts for sorted distinct integer days.

    Candidates are observed days scanned in increasing order; a candidate is accepted iff it passes the 90-observed-day window and per-block minimum tests and is at least 180 days after the previous accepted start.
    Counts are obtained by exact integer search; there is no floating-point accumulation.
    Time is O(n log n) with O(1) extra space beyond the output tuple.
    """
    arr = np.asarray(days)
    if arr.size == 0:
        return ()
    prev = None
    out = []
    for i in range(arr.size):
        s = int(arr[i])
        if prev is not None and s - prev < 180:
            continue
        end = s + 180
        total = int(np.searchsorted(arr, end, side='left')) - i
        if total < 90:
            continue
        ok = True
        for b in range(6):
            lo = s + 30 * b
            hi = s + 30 * (b + 1)
            c = int(np.searchsorted(arr, hi, side='left')) - int(np.searchsorted(arr, lo, side='left'))
            if c < 10:
                ok = False
                break
        if ok:
            out.append(s)
            prev = s
    return tuple(out)
