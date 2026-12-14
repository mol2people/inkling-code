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