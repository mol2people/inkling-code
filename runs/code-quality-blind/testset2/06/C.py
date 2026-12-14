import numpy as np

def band_counts(age, sex, edges):
    age = np.asarray(age, dtype=float)
    sex = np.asarray(sex, dtype=float)
    edges = np.asarray(edges, dtype=float)
    p = edges.shape[0] - 1
    keep = np.isfinite(age) & np.isfinite(sex) & ((sex == 0) | (sex == 1))
    keep &= (age >= edges[0]) & (age < edges[-1])
    band = np.searchsorted(edges, age[keep], side='right') - 1
    col = (sex[keep] == 0).astype(np.int64)          # female -> column 0, male -> column 1
    counts = np.bincount(band * 2 + col, minlength=2 * p).astype(np.int64).reshape(p, 2)
    return counts, (counts > 0).all(axis=1)