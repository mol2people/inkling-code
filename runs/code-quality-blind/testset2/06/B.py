import numpy as np

def band_counts(age, sex, edges):
    """Count female/male observations in p half-open age bands.

    Bands are [edges[b], edges[b+1]); observations with non-finite age or
    sex, age outside [edges[0], edges[-1]), or sex not exactly 0 (male) or 1
    (female) are ignored. Returns an int64 (p, 2) count array with female in
    column 0 and male in column 1, plus a boolean vector true where both
    counts are positive.
    """
    age = np.asarray(age, dtype=np.float64)
    sex = np.asarray(sex, dtype=np.float64)
    edges = np.asarray(edges, dtype=np.float64)
    p = edges.size - 1

    valid = (np.isfinite(age) & np.isfinite(sex)
             & (age >= edges[0]) & (age < edges[-1])
             & ((sex == 0) | (sex == 1)))
    counts = np.zeros((p, 2), dtype=np.int64)
    if valid.any():
        band = np.searchsorted(edges, age[valid], side='right') - 1
        sv = sex[valid]
        fem = sv == 1
        mal = sv == 0
        if fem.any():
            counts[:, 0] += np.bincount(band[fem], minlength=p)
        if mal.any():
            counts[:, 1] += np.bincount(band[mal], minlength=p)
    both = (counts[:, 0] > 0) & (counts[:, 1] > 0)
    return counts, both