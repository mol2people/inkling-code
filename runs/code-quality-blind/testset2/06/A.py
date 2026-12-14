import numpy as np

def band_counts(age, sex, edges):
    age = np.asarray(age, dtype=float).reshape(-1)
    sex = np.asarray(sex, dtype=float).reshape(-1)
    edges = np.asarray(edges, dtype=float).reshape(-1)
    p = edges.size - 1
    ok = (np.isfinite(age) & np.isfinite(sex) & ((sex == 0) | (sex == 1))
          & (age >= edges[0]) & (age < edges[-1]))
    b = np.searchsorted(edges, age[ok], side='right') - 1
    col = np.where(sex[ok] == 1, 0, 1)
    counts = np.zeros((p, 2), dtype=np.int64)
    np.add.at(counts, (b, col), 1)
    return counts, (counts[:, 0] > 0) & (counts[:, 1] > 0)