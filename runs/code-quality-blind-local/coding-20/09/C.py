import numpy as np

def power(beta, G, rss):
    beta = np.asarray(beta, dtype=np.float64)
    Gmat = np.asarray(G, dtype=np.float64)
    ns = np.asarray(rss, dtype=np.float64)
    if Gmat.ndim != 3 or Gmat.shape[1:] != (2, 2):
        raise ValueError("G must have shape (k, 2, 2)")
    k = Gmat.shape[0]
    if beta.shape[-1] != 2 * k:
        raise ValueError("last beta dimension must equal 2*k")
    lead = beta.shape[:-1]
    c = beta[..., 0::2]
    s = beta[..., 1::2]
    q = (Gmat[:, 0, 0] * c * c
         + (Gmat[:, 0, 1] + Gmat[:, 1, 0]) * c * s
         + Gmat[:, 1, 1] * s * s)
    if ns.ndim == 0:
        out = q / ns
    elif ns.shape == lead:
        out = q / ns[..., None]
    else:
        raise ValueError("rss must be a scalar or have the leading shape of beta")
    return np.clip(out, 0.0, 1.0)
