<!-- profile=gpt-6-luna-low-ck qid=6 ts=2026-12-15T13:31:42+01:00 -->
<!-- answer -->
import numpy as np

def band_counts(age, sex, edges):
    age = np.asarray(age)
    sex = np.asarray(sex)
    edges = np.asarray(edges)
    p = edges.size - 1
    counts = np.zeros((p, 2), dtype=np.int64)
    valid = np.isfinite(age) & np.isfinite(sex) & ((sex == 0) | (sex == 1))
    valid &= (age >= edges[0]) & (age < edges[-1])
    bands = np.searchsorted(edges, age[valid], side='right') - 1
    columns = 1 - sex[valid].astype(np.int64)
    np.add.at(counts, (bands, columns), 1)
    return counts, (counts[:, 0] > 0) & (counts[:, 1] > 0)
