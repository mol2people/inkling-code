<!-- profile=glm53-flash-ck qid=9 wall=240 completion_tokens=400 rounds=2 execs=4 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:19:35Z -->

<!-- tool transcript (not submitted) -->
Reshaped beta to (..., k, 2) so pair j is b[..., j, :]. Quadratic forms computed with two einsums: GB = einsum('...ka,kai->...ki', b, G) applies each Gram matrix to its pair, then q = einsum('...ki,...ki->...k', GB, b); no Python loops, works for unbatched and batched, contiguous or not. rss is broadcast as a scalar or with a trailing axis added so each replicate divides by its own rss. Verified against an explicit per-pair loop for unbatched, batched and Fortran-order strided inputs, and checked clipping at 0 and 1.

<!-- answer -->
import numpy as np

def power(beta, G, rss):
    """Per-pair quadratic forms beta_j^T G_j beta_j / rss_j, clipped to [0, 1].
    beta has shape (..., 2k); G has shape (k, 2, 2); rss is scalar or has
    shape beta.shape[:-1]. Vectorized, no Python loops."""
    beta = np.asarray(beta, dtype=float)
    G = np.asarray(G, dtype=float)
    k = beta.shape[-1] // 2
    b = beta.reshape(beta.shape[:-1] + (k, 2))
    GB = np.einsum('...ka,kai->...ki', b, G)
    q = np.einsum('...ki,...ki->...k', GB, b)
    rss = np.asarray(rss, dtype=float)
    if rss.ndim == 0:
        v = q / rss
    else:
        v = q / rss[..., None]
    return np.clip(v, 0.0, 1.0)
