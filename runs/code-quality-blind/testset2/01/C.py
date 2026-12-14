import numpy as np

def boot_indices(labels, strata, B, seed):
    """Stratified bootstrap index draws.

    Groups positions by the exact (label, stratum) pair and, visiting cells in
    ascending (label, stratum) natural order with positions in ascending index
    order, makes one Generator(PCG64(int(seed))).choice(positions, size=(B,
    cell_size), replace=True) call per cell, scattering each block's columns
    onto that cell's ascending positions. Returns an int64 array of shape
    (B, n); column j of every row holds a position drawn from the cell
    containing position j.
    """
    labels = np.asarray(labels)
    strata = np.asarray(strata)
    n = labels.shape[0]
    gen = np.random.Generator(np.random.PCG64(int(seed)))

    cells = {}
    for i in range(n):
        lab = labels[i]
        sta = strata[i]
        key = (lab.item() if hasattr(lab, "item") else lab,
               sta.item() if hasattr(sta, "item") else sta)
        cells.setdefault(key, []).append(i)

    out = np.empty((B, n), dtype=np.int64)
    for key in sorted(cells):
        pos = np.array(cells[key], dtype=np.int64)
        block = gen.choice(pos, size=(B, pos.size), replace=True)
        out[:, pos] = block
    return out