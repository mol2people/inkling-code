<!-- profile=minimax-m31-flash-ck qid=5 ts=2026-12-16T00:52:49+01:00 -->
<!-- answer -->
import numpy as np


def se(X, V):
    """Pointwise standard errors of the predictions X @ beta.

    se_i = sqrt(max(x_i^T V x_i, 0)) for each row i of X, where V is the
    coefficient covariance matrix.

    The quadratic form is contracted with ``einsum`` so the cost is O(n p^2)
    and the working memory is O(n p); no n-by-n array is ever formed.
    """
    X = np.asarray(X, dtype=np.float64)
    V = np.asarray(V, dtype=np.float64)
    var = np.einsum('ij,jk,ik->i', X, V, X)
    var = np.maximum(var, 0.0)
    return np.sqrt(var)
