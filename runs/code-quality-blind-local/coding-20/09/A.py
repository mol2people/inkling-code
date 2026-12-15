import numpy as np


def power(beta, G, rss):
    """Harmonic power: per-pair quadratic form normalized by rss and clipped to [0,1].

    beta has shape (..., 2*k) with alternating cosine/sine coefficients; G has
    shape (k, 2, 2) (symmetric); rss is a positive scalar or has beta's leading
    shape. Returns shape (..., k), float64.
    """
    beta = np.asarray(beta, dtype=np.float64)
    G = np.asarray(G, dtype=np.float64)
    rss = np.asarray(rss, dtype=np.float64)

    c = beta[..., 0::2]  # cosine coefficients, shape (..., k)
    s = beta[..., 1::2]  # sine coefficients, shape (..., k)

    a = G[:, 0, 0]
    b = G[:, 0, 1]
    d = G[:, 1, 1]

    # Quadratic form [c, s] @ G_j @ [c, s] for each pair j (G symmetric).
    q = a * c * c + 2.0 * b * c * s + d * s * s

    # rss[..., None] broadcasts a scalar rss (shape (1,)) and a leading-shape
    # rss (...) against the trailing pair axis k.
    return np.clip(q / rss[..., None], 0.0, 1.0)
