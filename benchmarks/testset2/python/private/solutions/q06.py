import numpy as np


def band_counts(age, sex, edges):
    age = np.asarray(age, dtype=np.float64)
    sex = np.asarray(sex, dtype=np.float64)
    edges = np.asarray(edges, dtype=np.float64)
    p = edges.size - 1
    counts = np.zeros((p, 2), dtype=np.int64)
    ok = (
        np.isfinite(age)
        & np.isfinite(sex)
        & ((sex == 0.0) | (sex == 1.0))
        & (age >= edges[0])
        & (age < edges[-1])
    )
    if np.any(ok):
        band = np.searchsorted(edges, age[ok], side="right") - 1
        s = sex[ok]
        female = s == 1.0
        male = s == 0.0
        counts[:, 0] = np.bincount(band[female], minlength=p)
        counts[:, 1] = np.bincount(band[male], minlength=p)
    shared = (counts[:, 0] > 0) & (counts[:, 1] > 0)
    return counts, shared
