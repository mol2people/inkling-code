<!-- profile=gpt-oss-120b-ck qid=9 ts=2026-12-16T15:02:00 -->
<!-- answer -->
import numpy as np

def power(beta: np.ndarray, G: np.ndarray, rss):
    """Quadratic‑form power for each cosine/sine pair.
    beta shape (..., 2*k) with alternating cosine/sine coefficients.
    G shape (k, 2, 2) containing symmetric Gram matrices.
    rss scalar or broadcastable to the leading shape of beta.
    Returns values in [0, 1] of shape (..., k).
    """
    beta = np.asarray(beta, dtype=np.float64)
    G = np.asarray(G, dtype=np.float64)
    # reshape coefficients to (..., k, 2)
    *batch, two_k = beta.shape
    k = G.shape[0]
    coeff = beta.reshape(*batch, k, 2)
    # quadratic form via einsum: c_i^T G_i c_i
    quad = np.einsum('...ik,kij,...ij->...i', coeff, G, coeff)
    # broadcast rss
    rss_arr = np.asarray(rss, dtype=np.float64)
    # ensure rss has leading batch shape matching coeff without k dimension
    if rss_arr.ndim < len(batch):
        rss_arr = np.broadcast_to(rss_arr, batch)
    rss_exp = rss_arr[..., None]
    power_val = quad / rss_exp
    power_val = np.clip(power_val, 0.0, 1.0)
    return power_val
