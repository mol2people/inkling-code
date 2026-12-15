import numpy as np


def band_counts(age, sex, edges):
    """Count female/male observations in half-open bands [edges[b], edges[b+1]).

    Inputs are aligned 1-D arrays and p+1 finite increasing edges. Ages outside
    [edges[0], edges[-1]) and non-finite or non-{0,1} sex values are ignored.

    Complexity is O(n log p + k); the band index is found with searchsorted and
    counts are made with bincount. Sex is compared exactly (IEEE semantics);
    inputs are not modified. Returns (counts int64 of shape (p,2), mask bool).
    """
    age_arr = np.asarray(age)
    sex_arr = np.asarray(sex)
    edges_arr = np.asarray(edges, dtype=np.float64)
    p = int(edges_arr.size - 1)
    counts = np.zeros((max(p, 0), 2), dtype=np.int64)
    mask = np.zeros(max(p, 0), dtype=bool)
    if p <= 0:
        return counts, mask
    age_f = np.asarray(age, dtype=np.float64)
    band = np.searchsorted(edges_arr, age_f, side="right") - 1
    valid = (
        np.isfinite(age_f)
        & (age_f >= edges_arr[0])
        & (age_f < edges_arr[-1])
        & ((sex_arr == 0) | (sex_arr == 1))
        & (band >= 0)
        & (band < p)
    )
    female = valid & (sex_arr == 1)
    male = valid & (sex_arr == 0)
    counts[:, 0] = np.bincount(band[female], minlength=p)
    counts[:, 1] = np.bincount(band[male], minlength=p)
    mask = (counts[:, 0] > 0) & (counts[:, 1] > 0)
    return counts, mask
