<!-- profile=qwen38-27b-ck qid=1 wall=300 completion_tokens=2200 rounds=1 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T00:52:00+00:00 -->

<!-- tool transcript (not submitted) -->
```
Group positions by exact (label, stratum) tuple (fields kept separate, so a
delimiter in a label cannot merge cells). Generator = Generator(PCG64(int(seed))).
Visit cells in ascending (label, stratum) natural order via sorted() on the tuple
keys; positions within a cell are ascending (built by scanning i). One
gen.choice(pos, size=(B, cell_size), replace=True) per cell; scatter the block
into the cell's columns with out[:, pos] = block (column l of the block goes to
column pos[l], so column j holds a draw from the cell containing j). Returns
int64 (B, n); empty input -> (B, 0). Verified cell purity per column,
reproducibility for a fixed seed, numeric and string labels (incl. 'a|b' vs 'a'
delimiter trap), and the empty case.
```

<!-- answer -->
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
