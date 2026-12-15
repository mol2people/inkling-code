import numpy as np
from numpy.random import Generator, PCG64


def boot_indices(labels, strata, B, seed):
    """Draw bootstrap indices per (label, stratum) cell.

    Cells are visited in ascending order of the exact pair (label, stratum)
    (each array's natural order), positions are kept ascending, and one
    Generator(PCG64(int(seed))) makes one rng.choice call per cell.
    Returns an int64 array of shape (B, n).

    Runs in O(n log n) time and O(n) space (dominated by the cell sort).
    """
    labels = np.asarray(labels)
    strata = np.asarray(strata)
    n = labels.shape[0]
    B = int(B)
    result = np.empty((B, n), dtype=np.int64)
    if n == 0:
        return result

    rng = Generator(PCG64(int(seed)))

    lab = labels.tolist()
    st = strata.tolist()

    groups = {}
    for i, (l, s) in enumerate(zip(lab, st)):
        groups.setdefault((l, s), []).append(i)

    keys = sorted(groups.keys(), key=lambda k: (k[0], k[1]))

    for key in keys:
        p = np.array(groups[key], dtype=np.int64)
        block = rng.choice(p, size=(B, p.size), replace=True)
        result[:, p] = block

    return result
