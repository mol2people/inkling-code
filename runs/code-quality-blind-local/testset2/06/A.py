import numpy as np

def band_counts(age, sex, edges):
    """Count female/male per band; female column 0, male column 1.

    Ages outside [edges[0], edges[-1]) and any non-finite age or sex are ignored;
    sex values other than exactly 0 (male) or 1 (female) are dropped.
    Time: O(n log p) searchsort + O(n + p) bincount; exact integer counts, no approximation.
    """
    age = np.asarray(age)
    sex = np.asarray(sex)
    edges = np.asarray(edges, dtype=np.float64)
    p = edges.shape[0] - 1
    counts = np.zeros((p, 2), dtype=np.int64)
    both = np.zeros(p, dtype=bool)
    if p == 0 or age.size == 0:
        return counts, both
    a = age.astype(np.float64, copy=False)
    s = sex.astype(np.float64, copy=False)
    keep = (np.isfinite(a) & np.isfinite(s)
            & ((s == 0.0) | (s == 1.0))
            & (a >= edges[0]) & (a < edges[-1]))
    if not keep.any():
        return counts, both
    bands = np.searchsorted(edges, a[keep], side='right') - 1
    sk = s[keep]
    counts[:, 0] = np.bincount(bands[sk == 1.0], minlength=p)
    counts[:, 1] = np.bincount(bands[sk == 0.0], minlength=p)
    both = (counts[:, 0] > 0) & (counts[:, 1] > 0)
    return counts, both
