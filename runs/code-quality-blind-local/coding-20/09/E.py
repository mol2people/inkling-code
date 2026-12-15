import numpy as np

def power(beta, G, rss):
    beta = np.asarray(beta, dtype=np.float64)
    G = np.asarray(G, dtype=np.float64)
    rss = np.asarray(rss, dtype=np.float64)
    c = beta[..., 0::2]
    s = beta[..., 1::2]
    q = c * c * G[..., 0, 0] + 2.0 * c * s * G[..., 0, 1] + s * s * G[..., 1, 1]
    return np.clip(q / rss[..., None], 0.0, 1.0)
