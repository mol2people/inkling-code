import numpy as np

def se(X, V):
    X = np.asarray(X, dtype=float)
    V = np.asarray(V, dtype=float)
    var = np.einsum('ij,ij->i', X @ V, X)  # O(n p^2) time, O(n p) memory
    return np.sqrt(np.maximum(var, 0.0))