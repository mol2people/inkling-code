<!-- profile=minimax-m31-flash-ck qid=1 ts=2026-12-16T00:52:49+01:00 -->
<!-- answer -->
import numpy as np


def boot_indices(labels, strata, B, seed):
    """Stratified bootstrap index draws.

    Positions are grouped by the exact pair (label, stratum) with the two
    fields kept separate, cells are visited in ascending order of that pair,
    and each cell makes exactly one ``Generator(PCG64(int(seed))).choice`` call
    of shape (B, cell_size) with replacement.  The block of draws is scattered
    into the cell's own columns so that column j of every row holds a position
    drawn from the cell containing j.

    Reproducible from the description alone: O(n log n + B n) time and
    O(B n) memory for the output.
    """
    labels = np.asarray(labels)
    strata = np.asarray(strata)
    if labels.ndim != 1 or strata.ndim != 1 or labels.shape != strata.shape:
        raise ValueError('labels and strata must be equal-length 1-D arrays')
    n = labels.size
    out = np.empty((int(B), n), dtype=np.int64)
    if n == 0:
        return out

    cells = {}
    for i in range(n):
        key = (labels[i], strata[i])
        bucket = cells.get(key)
        if bucket is None:
            cells[key] = [i]
        else:
            bucket.append(i)

    rng = np.random.Generator(np.random.PCG64(int(seed)))
    for key in sorted(cells):
        pos = np.asarray(cells[key], dtype=np.int64)
        draws = rng.choice(pos, size=(int(B), pos.size), replace=True)
        out[:, pos] = draws
    return out
