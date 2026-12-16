<!-- profile=gpt-oss-120b-ck qid=6 ts=2026-12-16T15:11:00 -->
<!-- answer -->
import numpy as np

def band_counts(age, sex, edges):
    """Count observations in half‑open age bands by sex.
    Returns (p,2) int64 array (female column 0, male column 1) and a bool vector.
    """
    age = np.asarray(age, dtype=np.float64)
    sex = np.asarray(sex, dtype=np.int64)
    edges = np.asarray(edges, dtype=np.float64)
    p = edges.size - 1
    counts = np.zeros((p, 2), dtype=np.int64)
    # valid observations
    valid = np.isfinite(age) & np.isin(sex, [0, 1])
    age_valid = age[valid]
    sex_valid = sex[valid]
    # bin indices
    bins = np.searchsorted(edges, age_valid, side='right') - 1
    mask = (bins >= 0) & (bins < p) & (age_valid >= edges[0]) & (age_valid < edges[-1])
    bins = bins[mask]
    sex_valid = sex_valid[mask]
    # column: 0 female (sex==1), 1 male (sex==0)
    cols = 1 - sex_valid
    np.add.at(counts, (bins, cols), 1)
    both_positive = (counts[:, 0] > 0) & (counts[:, 1] > 0)
    return counts, both_positive
