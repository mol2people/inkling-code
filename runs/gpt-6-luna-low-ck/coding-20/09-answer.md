<!-- profile=gpt-6-luna-low-ck qid=9 ts=2026-12-15T13:27:52+01:00 -->
<!-- answer -->
import numpy as np

def power(beta, G, rss):
    beta = np.asarray(beta, dtype=np.float64)
    G = np.asarray(G, dtype=np.float64)
    rss = np.asarray(rss, dtype=np.float64)
    pairs = beta.reshape(beta.shape[:-1] + (beta.shape[-1] // 2, 2))
    forms = np.einsum('...ki,...kij,...kj->...k', pairs, G, pairs)
    return np.clip(forms / rss[..., None], 0.0, 1.0)
