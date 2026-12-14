import numpy as np


def band_counts(age, sex, edges):
    """Counts of observations in the p half-open bands [edges[b], edges[b+1])
    with 0 male / 1 female, as int64 array (p, 2) (female column 0, male
    column 1), plus a boolean vector True where both counts are positive.
    Ignores non-finite age or sex, ages outside [edges[0], edges[-1]), and
    sexes other than exactly 0 or 1."""
    a = np.asarray(age, dtype=float).ravel()
    s = np.asarray(sex, dtype=float).ravel()
    e = np.asarray(edges, dtype=float).ravel()
    p = e.size - 1
    valid = (np.isfinite(a) & np.isfinite(s)
             & (a >= e[0]) & (a < e[-1]) & ((s == 0.0) | (s == 1.0)))
    av = a[valid]
    sv = s[valid]
    idx = np.searchsorted(e, av, side='right') - 1
    female = sv == 1.0
    counts = np.zeros((p, 2), dtype=np.int64)
    counts[:, 0] = np.bincount(idx[female], minlength=p)[:p]
    counts[:, 1] = np.bincount(idx[~female], minlength=p)[:p]
    both = (counts[:, 0] > 0) & (counts[:, 1] > 0)
    return counts, both