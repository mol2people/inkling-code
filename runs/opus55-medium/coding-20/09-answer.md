<!-- profile=opus55-medium qid=9 wall=14 completion_tokens=900 rounds=3 execs=1 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:43:36Z -->

<!-- tool transcript (not submitted) -->
Reshape beta (...,2k)->(...,k,2) (copies if noncontiguous), einsum '...ki,kij,...kj->...k' with G (k,2,2), divide by rss[...,None] (scalar or leading shape broadcast), clip [0,1]. Tested vs loop reference on (4,5,2k) batch, unbatched vector, Fortran-order strided slice, scalar rss with batch, clipping to 1, empty batch, warnings-as-errors.

<!-- answer -->
import numpy as np

def power(beta, G, rss):
    beta = np.asarray(beta, dtype=float)
    G = np.asarray(G, dtype=float)
    rss = np.asarray(rss, dtype=float)
    k = G.shape[0]
    b = beta.reshape(beta.shape[:-1] + (k, 2))
    q = np.einsum('...ki,kij,...kj->...k', b, G, b)
    return np.clip(q / rss[..., None], 0.0, 1.0)
