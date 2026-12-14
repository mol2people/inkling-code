<!-- profile=glm53-flash-ck qid=5 wall=180 completion_tokens=300 rounds=1 execs=3 checks=0 mode=agentic repl=yes check_tool=no max_tokens=16384 temperature=1.0 ts=2026-12-14T15:19:35Z -->

<!-- tool transcript (not submitted) -->
Prediction variance for row i is x_i^T V x_i = diag(X V X^T). Avoided the n by n product by forming Z = X V (n by p) and taking the row-wise dot with X via einsum. Clipped negative variances to zero before the sqrt. Verified against the dense diag(X V X^T) reference for several (n,p) including p=0, and on a noncontiguous slice.

<!-- answer -->
import numpy as np

def se(X, V):
    """Standard errors of predictions X beta with Cov(beta) = V.
    O(n p^2) time, O(n p) extra memory; no n by n array is formed."""
    X = np.asarray(X, dtype=float)
    V = np.asarray(V, dtype=float)
    Z = X @ V
    var = np.einsum('ij,ij->i', Z, X)
    var = np.maximum(var, 0.0)
    return np.sqrt(var)
