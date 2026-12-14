<!-- profile=glm53-flash-ck qid=1 wall=420 completion_tokens=500 rounds=2 execs=4 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:21:07Z -->

<!-- tool transcript (not submitted) -->
Cells keyed by exact (label, stratum) tuples via .item() so a delimiter inside a label cannot merge cells; positions collected in ascending index order. Generator(PCG64(int(seed))), cells visited in sorted tuple order (label first, natural order per field), exactly one rng.choice(positions, size=(B, cell_size), replace=True) per cell, block scattered to the cell's own columns in ascending-position order. Verified equality with a hand-rolled reference (string and numeric labels), a delimiter-collision case that a joined-string key would merge ('b','x|1') vs ('b,x','1'), per-column cell membership, reproducibility, and the empty-input shape (B, 0).

<!-- answer -->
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
