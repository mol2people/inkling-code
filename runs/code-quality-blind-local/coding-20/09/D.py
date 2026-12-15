import numpy as np

def power(beta, G, rss):
    beta = np.asarray(beta, dtype=np.float64)
    G = np.asarray(G, dtype=np.float64)
    rss_arr = np.asarray(rss, dtype=np.float64)

    leading = beta.shape[:-1]
    k = beta.shape[-1] // 2
    pairs = np.reshape(beta, leading + (k, 2))

    cos = pairs[..., 0]
    sin = pairs[..., 1]
    g00 = G[..., 0, 0]
    g01 = G[..., 0, 1]
    g10 = G[..., 1, 0]
    g11 = G[..., 1, 1]

    qf = g00 * cos * cos + (g01 + g10) * cos * sin + g11 * sin * sin

    if rss_arr.shape == ():
        divisor = rss_arr
    else:
        divisor = np.reshape(rss_arr, leading + (1,))
    return np.clip(qf / divisor, 0.0, 1.0)
