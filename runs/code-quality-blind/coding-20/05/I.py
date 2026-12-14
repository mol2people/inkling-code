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