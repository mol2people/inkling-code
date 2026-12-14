<!-- profile=dsv41-flash-ck qid=1 wall=160 completion_tokens=250 rounds=2 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:24:48Z -->

<!-- tool transcript (not submitted) -->
```
Read prompt. Grouped positions by tuple (label, stratum) using tolist() values so fields stay
separate; sorted cell keys naturally; created Generator(PCG64(int(seed))) and made exactly one
choice(pos, size=(B, cell_size), replace=True) per cell, scattering into out[:, pos].
Tested against manual reference with delimiter-containing labels, empty input (B,0) int64,
numeric labels/strata, and input preservation.
```

<!-- answer -->
import numpy as np


def boot_indices(labels, strata, B, seed):
    """Stratified bootstrap index draws of shape (B, n) and dtype int64.

    Complexity: O(n + B n) time and O(B n) memory for the output.
    One Generator(PCG64(int(seed))) call stream with exactly one rng.choice per cell.
    """
    labels = np.asarray(labels)
    strata = np.asarray(strata)
    n = labels.size
    B = int(B)
    if n == 0:
        return np.empty((B, 0), dtype=np.int64)
    cells = {}
    for i, (lab, st) in enumerate(zip(labels.tolist(), strata.tolist())):
        cells.setdefault((lab, st), []).append(i)
    rng = np.random.Generator(np.random.PCG64(int(seed)))
    out = np.empty((B, n), dtype=np.int64)
    for key in sorted(cells):
        pos = np.asarray(cells[key], dtype=np.int64)
        draws = rng.choice(pos, size=(B, pos.size), replace=True)
        out[:, pos] = draws
    return out
