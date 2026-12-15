import numpy as np


def band_counts(age, sex, edges):
    """Banded counts of aligned age/sex observations.

    Returns (counts, mask): int64 counts of shape (p, 2) with female in
    column 0 and male in column 1, and a boolean mask that is True where
    both counts are positive. Ages outside [edges[0], edges[-1]) and any
    non-finite age/sex or sex not exactly 0 or 1 are ignored.
    """
    age = np.asarray(age, dtype=np.float64)
    sex = np.asarray(sex, dtype=np.float64)
    edges = np.asarray(edges, dtype=np.float64)
    p = edges.size - 1

    valid = np.isfinite(age) & np.isfinite(sex) & ((sex == 0.0) | (sex == 1.0))
    a = age[valid]
    s = sex[valid].astype(np.int64)

    in_range = (a >= edges[0]) & (a < edges[-1])
    a, s = a[in_range], s[in_range]

    counts = np.zeros((p, 2), dtype=np.int64)
    if a.size:
        idx = np.searchsorted(edges, a, side="right") - 1
        # Flatten layout of (p, 2): female (s=1) at 2b, male (s=0) at 2b+1.
        flat = np.bincount(idx * 2 + (1 - s), minlength=2 * p)
        counts = flat.reshape(p, 2)

    mask = (counts[:, 0] > 0) & (counts[:, 1] > 0)
    return counts, mask
