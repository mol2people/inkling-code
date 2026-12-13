import numpy as np


def boot_indices(labels, strata, B, seed):
    labels = np.asarray(labels)
    strata = np.asarray(strata)
    n = labels.shape[0]
    B = int(B)
    out = np.empty((B, n), dtype=np.int64)
    if n == 0:
        return out
    order = np.lexsort((strata, labels))
    lab = labels[order]
    st = strata[order]
    cut = np.flatnonzero((lab[1:] != lab[:-1]) | (st[1:] != st[:-1])) + 1
    rng = np.random.Generator(np.random.PCG64(int(seed)))
    for idx in np.split(order, cut):
        out[:, idx] = rng.choice(idx, size=(B, len(idx)), replace=True)
    return out
