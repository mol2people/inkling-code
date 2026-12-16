<!-- profile=gemma4-26b-a4b-ck qid=6 ts=2026-12-16T00:00:00Z -->
<!-- answer -->
import numpy as np

def band_counts(age, sex, edges):
    p = len(edges) - 1
    counts = np.zeros((p, 2), dtype=np.int64)
    for b in range(p):
        lower = edges[b]
        upper = edges[b+1]
        mask = (age >= lower) & (age < upper) & np.isfinite(age) & np.isfinite(sex) & ((sex == 0) | (sex == 1))
        counts[b, 0] = np.sum(mask & (sex == 0))
        counts[b, 1] = np.sum(mask & (sex == 1))
    both_positive = np.all(counts > 0, axis=1)
    return counts, both_positive
