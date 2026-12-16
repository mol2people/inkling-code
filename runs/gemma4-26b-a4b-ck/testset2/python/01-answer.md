<!-- profile=gemma4-26b-a4b-ck qid=1 ts=2026-12-16T00:00:00Z -->
<!-- answer -->
import numpy as np
from numpy.random import Generator, PCG64

def boot_indices(labels, strata, B, seed):
    n = len(labels)
    if n == 0:
        return np.zeros((B, 0), dtype=np.int64)
    cells = {}
    for i in range(n):
        key = (labels[i], strata[i])
        if key not in cells:
            cells[key] = []
        cells[key].append(i)
    sorted_keys = sorted(cells.keys())
    gen = Generator(PCG64(int(seed)))
    res = np.zeros((B, n), dtype=np.int64)
    for key in sorted_keys:
        positions = sorted(cells[key])
        cell_size = len(positions)
        draws = gen.choice(positions, size=(B, cell_size), replace=True)
        for i, pos in enumerate(positions):
            res[:, pos] = draws[:, i]
    return res
