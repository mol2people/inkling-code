import numpy as np

def power(beta, G, rss):
    beta = np.asarray(beta, dtype=float)
    G = np.asarray(G, dtype=float)
    rss = np.asarray(rss, dtype=float)
    b = beta.reshape(beta.shape[:-1] + (-1, 2))
    c, s = b[..., 0], b[..., 1]
    q = c * c * G[:, 0, 0] + (c * s) * (G[:, 0, 1] + G[:, 1, 0]) + s * s * G[:, 1, 1]
    if rss.ndim:
        rss = rss[..., None]
    return np.clip(q / rss, 0.0, 1.0)