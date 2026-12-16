<!-- profile=llama33-70b-ck qid=9 ts=2026-12-16T00:32:22+01:00 -->
<!-- answer -->
import numpy as np


def power(beta, G, rss):
    """Return clipped pairwise quadratic forms divided by their replicate rss."""
    beta = np.asarray(beta, dtype=np.float64)
    G = np.asarray(G, dtype=np.float64)
    rss = np.asarray(rss, dtype=np.float64)
    leading = beta.shape[:-1]
    k = beta.shape[-1] // 2
    pairs = beta.reshape(leading + (k, 2))
    quad = np.einsum("...kj,...kjl,...kl->...k", pairs, G, pairs)
    if rss.ndim == 0:
        ratio = quad / rss
    else:
        ratio = quad / rss[..., None]
    return np.clip(ratio, 0.0, 1.0)
