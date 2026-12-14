<!-- profile=sonnet55_low qid=1 wall=12 completion_tokens=600 rounds=1 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:38:14Z -->

<!-- tool transcript (not submitted) -->
lexsort((strata,labels)) gives cells in ascending (label,stratum) order with ascending positions (stable); boundaries from either field changing, so delimiters cannot merge cells. One Generator(PCG64(seed)).choice per cell, scattered into that cell's columns. Checked against a dict/tuple reference with the same call order (identical), delimiter-containing labels, empty input, numeric labels.

<!-- answer -->
import numpy as np

def boot_indices(labels, strata, B, seed):
    from numpy.random import Generator, PCG64
    labels = np.asarray(labels)
    strata = np.asarray(strata)
    n = labels.shape[0]
    B = int(B)
    out = np.empty((B, n), dtype=np.int64)
    if n == 0:
        return out
    gen = Generator(PCG64(int(seed)))
    order = np.lexsort((strata, labels))          # stable: ascending index inside a cell
    ls, ss = labels[order], strata[order]
    change = np.empty(n, dtype=bool)
    change[0] = True
    change[1:] = (ls[1:] != ls[:-1]) | (ss[1:] != ss[:-1])
    bounds = np.append(np.flatnonzero(change), n)
    for a, b in zip(bounds[:-1], bounds[1:]):
        pos = order[a:b].astype(np.int64)
        out[:, pos] = gen.choice(pos, size=(B, b - a), replace=True)
    return out
