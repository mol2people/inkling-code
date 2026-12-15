import numpy as np
from numpy.random import Generator, PCG64

def boot_indices(labels, strata, B, seed):
    labels = np.asarray(labels)
    strata = np.asarray(strata)
    n = labels.shape[0]
    result = np.zeros((B, n), dtype=np.int64)
    if n == 0:
        return result
    cells = {}
    for i in range(n):
        cells.setdefault((labels[i], strata[i]), []).append(i)
    sorted_keys = sorted(cells, key=lambda k: (k[0], k[1]))
    gen = Generator(PCG64(int(seed)))
    for key in sorted_keys:
        pos = np.array(cells[key], dtype=np.intp)
        block = gen.choice(pos, size=(B, pos.size), replace=True)
        result[:, pos] = block
    return result
