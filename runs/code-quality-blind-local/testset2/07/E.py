import numpy as np

def window_starts(days):
    """Return the tuple of greedily chosen valid 180-day window starts."""
    arr = np.asarray(days)
    if arr.size == 0:
        return ()

    valid = np.ones(arr.shape, dtype=bool)
    for b in range(6):
        left = np.searchsorted(arr, arr + 30 * b, side="left")
        right = np.searchsorted(arr, arr + 30 * (b + 1), side="left")
        valid &= (right - left) >= 10

    total = (
        np.searchsorted(arr, arr + 180, side="left")
        - np.searchsorted(arr, arr, side="left")
    )
    valid &= total >= 90

    starts = []
    last = None
    for s in arr[valid]:
        if last is None or s - last >= 180:
            starts.append(int(s))
            last = s
    return tuple(starts)
