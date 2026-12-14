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