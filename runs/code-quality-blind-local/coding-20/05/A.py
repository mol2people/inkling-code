import numpy as np

def se(X, V):
    """Standard errors of predictions (X @ beta) given coefficient covariance V.

    X: real array (n, p); V: real array (p, p) (symmetric covariance).
    Returns an (n,) float array: sqrt(max(X_i^T V X_i, 0)) for each row i.
    Never forms the n x n matrix X V X^T: cost is O(n p^2) time and O(n p + p^2) memory.
    """
    X = np.asarray(X, dtype=np.float64)
    V = np.asarray(V, dtype=np.float64)
    var = np.einsum('ij,jk,ik->i', X, V, X)   # var[i] = X[i] @ V @ X[i]
    return np.sqrt(np.maximum(var, 0.0))
