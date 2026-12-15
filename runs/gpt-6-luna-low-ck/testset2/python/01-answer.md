<!-- profile=gpt-6-luna-low-ck qid=1 ts=2026-12-15T13:31:42+01:00 -->
<!-- answer -->
import numpy as np

def boot_indices(labels, strata, B, seed):
    labels = np.asarray(labels)
    strata = np.asarray(strata)
    n = labels.size
    out = np.empty((B, n), dtype=np.int64)
    if n == 0:
        return out
    cells = {}
    for i, (label, stratum) in enumerate(zip(labels, strata)):
        cells.setdefault((label.item() if hasattr(label, 'item') else label,
                          stratum.item() if hasattr(stratum, 'item') else stratum), []).append(i)
    rng = np.random.Generator(np.random.PCG64(int(seed)))
    for key in sorted(cells):
        positions = np.asarray(cells[key], dtype=np.int64)
        out[:, positions] = rng.choice(positions, size=(B, positions.size), replace=True)
    return out
