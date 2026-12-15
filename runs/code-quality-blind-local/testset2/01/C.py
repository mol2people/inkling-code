import numpy as np
from numpy.random import PCG64, Generator


def boot_indices(labels, strata, B, seed):
    """Stratified bootstrap index draws.

    Cells are the exact (label, stratum) pairs, visited in ascending pair
    order with positions in ascending index order. Each cell gets exactly one
    ``Generator(PCG64(int(seed))).choice`` call of shape (B, cell_size), so
    results are bit-for-bit reproducible from the description; total draw
    cost is O(B * n) in double precision.
    """
    labels = np.asarray(labels)
    strata = np.asarray(strata)
    if labels.ndim != 1 or strata.ndim != 1:
        raise ValueError("labels and strata must be one-dimensional arrays")
    if labels.shape[0] != strata.shape[0]:
        raise ValueError("labels and strata must have equal length")
    B = int(B)
    n = labels.shape[0]
    if n == 0:
        return np.empty((B, 0), dtype=np.int64)

    cells = {}
    for i in range(n):
        key = (labels[i], strata[i])
        if key in cells:
            cells[key].append(i)
        else:
            cells[key] = [i]

    rng = Generator(PCG64(int(seed)))
    out = np.empty((B, n), dtype=np.int64)
    for key in sorted(cells):
        pos = np.array(cells[key], dtype=np.int64)
        block = rng.choice(pos, size=(B, pos.shape[0]), replace=True)
        out[:, pos] = block
    return out
