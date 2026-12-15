import numpy as np


def boot_indices(labels, strata, B, seed):
    """Group positions by exact (label, stratum) pair and draw one resample
    for each cell with replacements.

    Positions are visited in ascending pair order and printed columns are filled in
    ascending position order. Exactly one generator.choice call is made per cell.
    """
    labels = np.asarray(labels)
    strata = np.asarray(strata)
    n = int(labels.shape[0])
    generator = np.random.Generator(np.random.PCG64(int(seed)))
    out = np.empty((B, n), dtype=np.int64)
    if n == 0:
        return out

    groups = {}
    for i in range(n):
        groups.setdefault((labels[i], strata[i]), []).append(i)

    col = 0
    for key in sorted(groups, key=lambda k: (k[0], k[1])):
        positions = np.asarray(groups[key], dtype=np.int64)
        width = positions.size
        choice = generator.choice(positions, size=(B, width), replace=True)
        out[:, col:col + width] = choice.astype(np.int64, copy=False)
        col += width

    return out
