<!-- profile=llama33-70b-ck qid=1 ts=2026-12-16T00:34:25+01:00 -->
<!-- answer -->
import numpy as np


def boot_indices(labels, strata, B, seed):
    labels_arr = np.asarray(labels)
    strata_arr = np.asarray(strata)
    n = labels_arr.shape[0]
    if n == 0:
        return np.empty((int(B), 0), dtype=np.int64)

    cells = {}
    for i in range(n):
        key = (labels_arr[i], strata_arr[i])
        if key in cells:
            cells[key].append(i)
        else:
            cells[key] = [i]

    rng = np.random.Generator(np.random.PCG64(int(seed)))
    out = np.empty((int(B), n), dtype=np.int64)
    for key in sorted(cells):
        positions = np.asarray(cells[key], dtype=np.int64)
        draws = rng.choice(positions, size=(int(B), positions.size), replace=True)
        out[:, positions] = draws
    return out
