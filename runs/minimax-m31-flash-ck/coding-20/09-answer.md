<!-- profile=minimax-m31-flash-ck qid=9 ts=2026-12-16T00:52:49+01:00 -->
<!-- answer -->
import numpy as np


def power(beta, G, rss):
    """Harmonic power of each coefficient pair.

    ``beta`` has shape (..., 2*k) with alternating cosine and sine
    coefficients; ``G`` holds k symmetric 2x2 Gram matrices, one per pair, and
    ``rss`` is a positive scalar or has shape beta.shape[:-1].  For pair i the
    quadratic form [c_i, s_i]^T G_i [c_i, s_i] is divided by the rss of its
    own replicate and clipped to [0, 1]; the result has shape (..., k).

    Fully vectorised: O(prod(batch) * k) time and memory, no Python loops.
    """
    beta = np.asarray(beta, dtype=np.float64)
    G = np.asarray(G, dtype=np.float64)
    rss = np.asarray(rss, dtype=np.float64)

    pairs = np.stack((beta[..., 0::2], beta[..., 1::2]), axis=-1)  # (..., k, 2)
    q = np.einsum('...ki,kij,...kj->...k', pairs, G, pairs)
    r = np.broadcast_to(rss[..., None], q.shape) if rss.ndim else np.full(q.shape, float(rss))
    out = q / r
    return np.clip(out, 0.0, 1.0)
