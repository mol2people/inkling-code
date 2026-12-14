<!-- profile=dsv41-flash-ck qid=9 wall=170 completion_tokens=230 rounds=2 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:26:05Z -->

<!-- tool transcript (not submitted) -->
```
Read prompt. Reshaped beta (..., 2k) to (..., k, 2) and used einsum '...ki,...kij,...kj->...k'
so G can be (k,2,2) or have leading batch dims broadcastable with beta. Divided by rss
(scalar or leading shape, expanded on last axis) and clipped to [0,1].
Tested unbatched, batched beta with shared G, batched G, scalar rss, noncontiguous beta, clipping.
```

<!-- answer -->
import numpy as np


def power(beta, G, rss):
    """Per-harmonic quadratic form divided by its replicate rss, clipped to [0, 1].

    Complexity: O(size(beta)) time and memory, fully vectorized with no Python loops.
    Works for unbatched and batched beta and broadcastable (k,2,2) Gram matrices.
    """
    beta = np.asarray(beta, dtype=np.float64)
    G = np.asarray(G, dtype=np.float64)
    rss = np.asarray(rss, dtype=np.float64)
    if beta.ndim == 0 or beta.shape[-1] % 2 != 0:
        raise ValueError("beta must have an even last dimension")
    k = beta.shape[-1] // 2
    b = beta.reshape(beta.shape[:-1] + (k, 2))
    q = np.einsum("...ki,...kij,...kj->...k", b, G, b)
    denom = rss[..., None] if rss.ndim > 0 else rss
    return np.clip(q / denom, 0.0, 1.0)
