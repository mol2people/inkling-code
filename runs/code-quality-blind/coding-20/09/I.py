import numpy as np

def power(beta, G, rss):
    beta = np.asarray(beta, dtype=float)
    G = np.asarray(G, dtype=float)
    rss = np.asarray(rss, dtype=float)
    k = G.shape[0]
    b = beta.reshape(beta.shape[:-1] + (k, 2))
    q = np.einsum('...ki,kij,...kj->...k', b, G, b)
    return np.clip(q / rss[..., None], 0.0, 1.0)