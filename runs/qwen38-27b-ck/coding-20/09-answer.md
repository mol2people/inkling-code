<!-- profile=qwen38-27b-ck qid=9 wall=420 completion_tokens=3200 rounds=2 execs=4 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T00:17:00+00:00 -->

<!-- tool transcript (not submitted) -->
```
beta (...,2k) -> B (...,k,2) pairs (cos,sin). q_k = B_ki G_kij B_kj computed as
T = einsum('...ki,kij->...kj', B, G); q = einsum('...kj,...kj->...k', B, T)
(also supports batched G (...,k,2,2)). out = clip(q/rss[...,None], 0, 1).
First version had a subscript bug in the second einsum (summed the free i
index too); caught it against per-row reference and fixed. Verified vs einsum
references: unbatched, 1-D batch, 2-D batch, batched G, noncontiguous
(transposed) beta, clipping of values above 1 and negative qforms, input
preservation.
```

<!-- answer -->
import numpy as np

def power(beta, G, rss):
    """Quadratic form of each (cos,sin) pair with its Gram matrix, divided by
    the replicate's rss and clipped to [0, 1]. Result shape (..., k)."""
    beta = np.asarray(beta, dtype=np.float64)
    G = np.asarray(G, dtype=np.float64)
    rss = np.asarray(rss, dtype=np.float64)
    k = beta.shape[-1] // 2
    B = beta.reshape(*beta.shape[:-1], k, 2)
    if G.ndim == 3:
        T = np.einsum('...ki,kij->...kj', B, G)
    else:
        T = np.einsum('...ki,...kij->...kj', B, G)
    q = np.einsum('...kj,...kj->...k', B, T)
    out = q / rss[..., None]
    return np.clip(out, 0.0, 1.0)
