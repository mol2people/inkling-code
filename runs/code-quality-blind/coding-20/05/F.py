import numpy as np


def se(X, V):
    """Return sqrt(max(x_i^T V x_i, 0)) for each row of X.

    Complexity: O(n p^2) arithmetic and O(n) extra memory; no n by n array is formed.
    Double precision is used throughout and inputs are not modified.
    """
    X = np.asarray(X, dtype=np.float64)
    V = np.asarray(V, dtype=np.float64)
    var = np.einsum("ij,jk,ik->i", X, V, X)
    np.maximum(var, 0.0, out=var)
    return np.sqrt(var)