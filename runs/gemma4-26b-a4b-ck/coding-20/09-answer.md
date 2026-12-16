<!-- profile=gemma4-26b-a4b-ck qid=9 ts=2026-12-16T00:49:53+01:00 -->
<!-- answer -->
import numpy as np


def power(beta, G, rss):
    """Return each harmonic pair's quadratic form divided by rss, clipped to [0, 1]."""
    beta = np.asarray(beta, dtype=np.float64)
    G = np.asarray(G, dtype=np.float64)
    rss = np.asarray(rss, dtype=np.float64)
    k = beta.shape[-1] // 2
    pairs = beta.reshape(beta.shape[:-1] + (k, 2))
    quad = np.einsum("...ki,...kij,...kj->...k", pairs, G, pairs)
    values = quad / rss[..., np.newaxis]
    return np.clip(values, 0.0, 1.0)
