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