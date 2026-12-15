import numpy as np

def se(X, V):
    """Standard errors of predictions X @ beta with coefficient covariance V (shapes (n,p), (p,p)).

    Returns a vector of length n: se_i = sqrt(max(x_i^T V x_i, 0)).
    Uses an n x p intermediate (X @ V) rather than an n by n array; O(n p^2).
    Inputs are not modified.
    """
    X = np.asarray(X, dtype=np.float64)
    V = np.asarray(V, dtype=np.float64)
    Y = X @ V
    var = np.einsum('ij,ij->i', Y, X)
    var = np.maximum(var, 0.0)
    return np.sqrt(var)
