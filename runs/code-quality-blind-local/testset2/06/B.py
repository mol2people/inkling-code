import numpy as np

def band_counts(age, sex, edges):
    age = np.asarray(age, dtype=np.float64)
    sex = np.asarray(sex, dtype=np.float64)
    edges = np.asarray(edges, dtype=np.float64)
    p = edges.size - 1
    counts = np.zeros((p, 2), dtype=np.int64)
    if age.size == 0:
        return counts, np.zeros(p, dtype=bool)
    finite = np.isfinite(age) & np.isfinite(sex)
    in_range = (age >= edges[0]) & (age < edges[-1])
    sex_ok = (sex == 0.0) | (sex == 1.0)
    mask = finite & in_range & sex_ok
    a = age[mask]
    s = sex[mask]
    if a.size:
        b = np.searchsorted(edges, a, side='right') - 1
        np.add.at(counts[:, 0], b, (s == 1.0).astype(np.int64))
        np.add.at(counts[:, 1], b, (s == 0.0).astype(np.int64))
    both = (counts[:, 0] > 0) & (counts[:, 1] > 0)
    return counts, both
