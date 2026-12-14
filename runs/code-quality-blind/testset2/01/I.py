import numpy as np

def boot_indices(labels, strata, B, seed):
    """Stratified bootstrap indices, shape (B, n), int64. Cells are exact
    (label, stratum) pairs; visited in ascending pair order (label first,
    natural order within each field); one Generator(PCG64(seed)).choice call
    per cell; draws scattered so column j holds draws from position j's cell."""
    lab = np.asarray(labels).ravel()
    strata = np.asarray(strata).ravel()
    n = lab.shape[0]
    out = np.empty((B, n), dtype=np.int64)
    if n == 0:
        return out
    cells = {}
    for i in range(n):
        key = (lab[i].item(), strata[i].item())
        cells.setdefault(key, []).append(i)
    rng = np.random.Generator(np.random.PCG64(int(seed)))
    for key in sorted(cells):
        pos = np.array(cells[key], dtype=np.int64)
        draws = rng.choice(pos, size=(B, pos.size), replace=True)
        out[:, pos] = draws
    return out