<!-- profile=gemma4-26b-a4b-ck qid=5 ts=2026-12-16T00:49:53+01:00 -->
<!-- answer -->
import numpy as np


def se(X, V):
    """Return standard errors of predictions X @ beta with coefficient covariance V."""
    X = np.asarray(X, dtype=np.float64)
    V = np.asarray(V, dtype=np.float64)
    XV = X @ V
    variances = np.einsum("ij,ij->i", XV, X)
    return np.sqrt(np.maximum(variances, 0.0))
