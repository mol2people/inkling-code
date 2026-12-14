import numpy as np
from numpy.random import Generator, PCG64

def boot_indices(labels, strata, B, seed):
    labels = np.asarray(labels)
    strata = np.asarray(strata)
    B = int(B)
    n = labels.shape[0]
    out = np.empty((B, n), dtype=np.int64)
    rng = Generator(PCG64(int(seed)))
    if n == 0:
        return out
    _, lc = np.unique(labels, return_inverse=True)
    _, sc = np.unique(strata, return_inverse=True)
    lc = lc.reshape(-1)
    sc = sc.reshape(-1)
    order = np.lexsort((np.arange(n), sc, lc))   # label, then stratum, then index
    ls, ss = lc[order], sc[order]
    brk = np.flatnonzero((ls[1:] != ls[:-1]) | (ss[1:] != ss[:-1])) + 1
    for pos in np.split(order, brk):
        pos = pos.astype(np.int64)
        out[:, pos] = rng.choice(pos, size=(B, pos.size), replace=True)
    return out