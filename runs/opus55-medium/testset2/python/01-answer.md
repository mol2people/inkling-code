<!-- profile=opus55-medium qid=1 wall=17 completion_tokens=1200 rounds=3 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:45:46Z -->

<!-- tool transcript (not submitted) -->
Factorize labels and strata separately with np.unique(return_inverse) (natural order per array, fields never concatenated), lexsort by (label code, stratum code, index), split at cell changes, one rng.choice(pos, size=(B,size)) per cell in ascending pair order, scatter into out[:, pos]. Tested vs naive sorted(set(zip())) reference with delimiter-collision strings ('a|b','c' vs 'a','b|c'), numeric labels, numpy-int seed, empty input -> (B,0), B=0.

<!-- answer -->
import numpy as np
from numpy.random import Generator, PCG64

def boot_indices(labels, strata, B, seed):
    labels = np.asarray(labels)
    strata = np.asarray(strata)
    B = int(B)
    n = labels.shape[0]
    out = np.empty((B, n), dtype=np.int64)
    rng = Generator(PCG64(int(seed)))
    if n == 0:
        return out
    _, lc = np.unique(labels, return_inverse=True)
    _, sc = np.unique(strata, return_inverse=True)
    lc = lc.reshape(-1)
    sc = sc.reshape(-1)
    order = np.lexsort((np.arange(n), sc, lc))   # label, then stratum, then index
    ls, ss = lc[order], sc[order]
    brk = np.flatnonzero((ls[1:] != ls[:-1]) | (ss[1:] != ss[:-1])) + 1
    for pos in np.split(order, brk):
        pos = pos.astype(np.int64)
        out[:, pos] = rng.choice(pos, size=(B, pos.size), replace=True)
    return out
