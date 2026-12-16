<!-- profile=llama33-70b-ck qid=5 ts=2026-12-16T00:32:22+01:00 -->
<!-- answer -->
import numpy as np


def se(X, V):
    """Return prediction standard errors with O(n*p^2) work and O(n*p) memory."""
    X = np.asarray(X, dtype=np.float64)
    V = np.asarray(V, dtype=np.float64)
    variances = np.sum((X @ V) * X, axis=1)
    return np.sqrt(np.maximum(variances, 0.0))
