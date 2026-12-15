import numpy as np
from numpy.random import Generator, PCG64


def boot_indices(labels, strata, B, seed):
    labels = np.asarray(labels)
    strata = np.asarray(strata)
    n = labels.shape[0]

    if n == 0:
        return np.empty((B, 0), dtype=np.int64)

    groups = {}
    for pos in range(n):
        key = (labels[pos], strata[pos])
        groups.setdefault(key, []).append(pos)

    keys = sorted(groups)

    rng = Generator(PCG64(int(seed)))
    out = np.empty((B, n), dtype=np.int64)

    for key in keys:
        p = np.array(groups[key], dtype=np.int64)
        choices = rng.choice(p, size=(B, p.size), replace=True)
        out[:, p] = choices

    return out
