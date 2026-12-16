<!-- profile=minimax-m31-flash-ck qid=6 ts=2026-12-16T00:52:49+01:00 -->
<!-- answer -->
import numpy as np


def band_counts(age, sex, edges):
    """Counts per age band and sex, plus a flag for bands with both sexes.

    Observations are counted in the p half-open bands [edges[b], edges[b+1]);
    ages outside [edges[0], edges[-1]) and observations with a non-finite age
    or sex are ignored, and observations whose sex is not exactly 0 (male) or
    1 (female) are dropped.  The returned int64 array has shape (p, 2) with
    females in column 0 and males in column 1; the boolean vector is true
    where both counts are positive.

    Cost is O(n log p) time and O(n + p) memory; the inputs are not modified.
    """
    age = np.atleast_1d(np.asarray(age, dtype=np.float64))
    sex = np.atleast_1d(np.asarray(sex))
    if sex.dtype.kind not in 'biuf':
        try:
            sex = sex.astype(np.float64)
        except (TypeError, ValueError):
            sex = np.zeros(sex.shape, dtype=np.float64)
    edges = np.asarray(edges, dtype=np.float64)

    p = edges.size - 1
    counts = np.zeros((p, 2), dtype=np.int64)
    if p <= 0 or age.size == 0:
        return counts, (counts[:, 0] > 0) & (counts[:, 1] > 0)

    valid = np.isfinite(age) & np.isfinite(sex)
    valid &= (sex == 0) | (sex == 1)
    valid &= (age >= edges[0]) & (age < edges[-1])

    idx = np.flatnonzero(valid)
    if idx.size == 0:
        return counts, (counts[:, 0] > 0) & (counts[:, 1] > 0)

    band = np.searchsorted(edges, age[idx], side='right') - 1
    sx = sex[idx]
    female = sx == 1
    male = sx == 0
    counts[:, 0] = np.bincount(band[female], minlength=p)[:p]
    counts[:, 1] = np.bincount(band[male], minlength=p)[:p]
    both = (counts[:, 0] > 0) & (counts[:, 1] > 0)
    return counts, both
