import numpy as np

def power(beta, G, rss):
    beta = np.asarray(beta, dtype=np.float64)
    G = np.asarray(G, dtype=np.float64)
    rss = np.asarray(rss, dtype=np.float64)
    k = beta.shape[-1] // 2
    leading = beta.shape[:-1]
    pair = beta.reshape(leading + (k, 2))
    c = pair[..., 0]
    s = pair[..., 1]
    G11 = G[..., 0, 0]
    G12 = G[..., 0, 1]
    G21 = G[..., 1, 0]
    G22 = G[..., 1, 1]
    qf = c * c * G11 + c * s * (G12 + G21) + s * s * G22
    rss_view = np.broadcast_to(np.expand_dims(rss, axis=-1), leading + (1,))
    return np.clip(qf / rss_view, 0.0, 1.0)
